"""Text generation through a chain of free LLM providers.

Order (configurable): Google Gemini (free API key), Groq (free API key),
Pollinations (no key needed). The first provider that answers wins; JSON answers
are parsed and validated, and a malformed answer counts as a failure so the
next attempt or provider is tried.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time

import requests

log = logging.getLogger("bvg.llm")


class LLMError(RuntimeError):
    pass


def extract_json(text: str):
    """Parse the first JSON object/array in an LLM answer (tolerates fences/prose)."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    starts = [i for i in (text.find("{"), text.find("[")) if i >= 0]
    if not starts:
        raise LLMError("no JSON found in answer")
    start = min(starts)
    opener = text[start]
    closer = "}" if opener == "{" else "]"
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                candidate = text[start : i + 1]
                candidate = re.sub(r",\s*([}\]])", r"\1", candidate)  # trailing commas
                return json.loads(candidate)
    raise LLMError("unterminated JSON in answer")


class LLM:
    def __init__(self, cfg):
        self.cfg = cfg["llm"]
        self.session = requests.Session()
        self.calls = []  # (provider, seconds) for the report
        # long answers are only safe with a keyed provider (keyless endpoints truncate ~1500 tokens)
        self.long_output = any(os.environ.get(k) for k in ("GEMINI_API_KEY", "GROQ_API_KEY", "POLLINATIONS_TOKEN"))

    # -- providers ---------------------------------------------------------
    def _gemini(self, system, prompt, temperature, json_mode, max_tokens):
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            return None
        model = self.cfg.get("gemini_model", "gemini-2.5-flash")
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        }
        if json_mode:
            body["generationConfig"]["responseMimeType"] = "application/json"
        r = self.session.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": key, "Content-Type": "application/json"},
            json=body,
            timeout=300,
        )
        r.raise_for_status()
        data = r.json()
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)

    def _openai_compatible(self, url, key, model, system, prompt, temperature, json_mode, max_tokens):
        body = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        headers = {"Content-Type": "application/json"}
        if key:
            headers["Authorization"] = f"Bearer {key}"
        r = self.session.post(url, headers=headers, json=body, timeout=300)
        if r.status_code == 400 and json_mode:  # some models reject response_format
            body.pop("response_format", None)
            r = self.session.post(url, headers=headers, json=body, timeout=300)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

    def _groq(self, system, prompt, temperature, json_mode, max_tokens):
        key = os.environ.get("GROQ_API_KEY")
        if not key:
            return None
        return self._openai_compatible(
            "https://api.groq.com/openai/v1/chat/completions", key,
            self.cfg.get("groq_model", "llama-3.3-70b-versatile"),
            system, prompt, temperature, json_mode, min(max_tokens, 8000),
        )

    def _pollinations(self, system, prompt, temperature, json_mode, max_tokens):
        key = os.environ.get("POLLINATIONS_TOKEN")
        url = (
            "https://gen.pollinations.ai/v1/chat/completions" if key else "https://text.pollinations.ai/openai"
        )
        # The keyless endpoint ignores temperature for some models; send it anyway.
        return self._openai_compatible(
            url, key, self.cfg.get("pollinations_model", "openai"),
            system, prompt, temperature, json_mode, max_tokens,
        )

    # -- public API ----------------------------------------------------------
    def complete(self, prompt, system="You are a helpful assistant.", *, temperature=0.8,
                 json_mode=False, max_tokens=8192, validate=None, attempts=3):
        """Return text (or parsed JSON when json_mode). `validate(obj)` may raise to reject."""
        errors = []
        for provider in self.cfg.get("providers", ["pollinations"]):
            fn = getattr(self, f"_{provider}", None)
            if fn is None:
                continue
            attempt, waits = 0, 0
            while attempt < attempts:
                t0 = time.time()
                try:
                    text = fn(system, prompt, temperature, json_mode, max_tokens)
                    if text is None:
                        break  # provider not configured
                    if not text.strip():
                        raise LLMError("empty answer")
                    result = extract_json(text) if json_mode else text.strip()
                    if validate:
                        validate(result)
                    self.calls.append((provider, round(time.time() - t0, 1)))
                    return result
                except Exception as e:  # noqa: BLE001 - any failure -> retry / next provider
                    wait = 5 * (attempt + 1)
                    if isinstance(e, requests.HTTPError) and e.response is not None:
                        code, body = e.response.status_code, e.response.text
                        retry = re.search(r"[Rr]etry after (\d+)", body) or \
                            re.search(r"(\d+)", e.response.headers.get("retry-after", "") or "")
                        if code in (402, 429) and waits < 30:
                            # rate limit, not a real failure: wait as told and try again
                            waits += 1
                            delay = int(retry.group(1)) + 2 if retry else 30
                            log.info("LLM %s rate-limited, waiting %ss", provider, delay)
                            time.sleep(delay)
                            continue
                        msg = f"HTTP {code}: {body[:200]}"
                    else:
                        msg = f"{type(e).__name__}: {str(e)[:200]}"
                    errors.append(f"{provider}#{attempt + 1}: {msg}")
                    log.warning("LLM %s attempt %d failed: %s", provider, attempt + 1, msg)
                    attempt += 1
                    time.sleep(wait)
        raise LLMError("all LLM providers failed:\n" + "\n".join(errors[-8:]))
