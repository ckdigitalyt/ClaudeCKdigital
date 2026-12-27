"""Bengali narration through a chain of TTS engines; one engine voices the whole video.

Engines, best first (each is skipped when its key or package is missing):
  maya_cpu     - Maya 2 Native on this machine's CPU (bvg/maya_cpu.py; MAYA_PYTHON = its venv). No key, no GPU;
                 about 2x real time on 4 cores.
  maya_kaggle  - Maya 2 Native on a free Kaggle T4 GPU (no credit card), KAGGLE_API_TOKEN; see bvg/maya_kaggle.py.
  maya_modal   - Maya 2 Native (Apache-2.0, Indian Bengali voices) on a Modal GPU, MODAL_TOKEN_ID/SECRET;
                 deploy bvg/modal_maya.py first. Most natural Kolkata-style narration we tested.
  google_chirp - Google Cloud TTS Chirp 3 HD (bn-IN), GOOGLE_TTS_API_KEY. 1M chars/month free; a billing
                 account must be attached to the Cloud project.
  gemini       - Gemini TTS, GEMINI_TTS_API_KEY (needs a paid-tier key: the free quota is too small)
  vits         - SYSPIN/IISc studio-recorded Bengali VITS voice (MIT), runs locally on CPU, no key
  edge         - Microsoft Edge neural voices (edge-tts), no key
  gtts         - Google Translate TTS, last resort

Scenes are synthesised sentence by sentence, so subtitle timing is exact for every engine.
If an engine fails on any scene, the WHOLE video is re-voiced with the next engine:
a video never mixes voices.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import logging
import os
import re
import subprocess
import unicodedata
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
import requests

from . import textutil as tu

log = logging.getLogger("bvg.tts")
SR = 48000


class EngineUnavailable(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# Bengali text normalisation (numbers -> words, punctuation the voices know)
# ---------------------------------------------------------------------------
_ONES = ("শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয় দশ এগারো বারো তেরো চোদ্দ পনেরো ষোলো সতেরো আঠারো উনিশ "
         "কুড়ি একুশ বাইশ তেইশ চব্বিশ পঁচিশ ছাব্বিশ সাতাশ আঠাশ উনত্রিশ ত্রিশ একত্রিশ বত্রিশ তেত্রিশ চৌত্রিশ "
         "পঁয়ত্রিশ ছত্রিশ সাঁইত্রিশ আটত্রিশ উনচল্লিশ চল্লিশ একচল্লিশ বিয়াল্লিশ তেতাল্লিশ চুয়াল্লিশ পঁয়তাল্লিশ "
         "ছেচল্লিশ সাতচল্লিশ আটচল্লিশ উনপঞ্চাশ পঞ্চাশ একান্ন বাহান্ন তিপ্পান্ন চুয়ান্ন পঞ্চান্ন ছাপ্পান্ন সাতান্ন "
         "আটান্ন উনষাট ষাট একষট্টি বাষট্টি তেষট্টি চৌষট্টি পঁয়ষট্টি ছেষট্টি সাতষট্টি আটষট্টি উনসত্তর সত্তর "
         "একাত্তর বাহাত্তর তিয়াত্তর চুয়াত্তর পঁচাত্তর ছিয়াত্তর সাতাত্তর আটাত্তর উনআশি আশি একাশি বিরাশি তিরাশি "
         "চুরাশি পঁচাশি ছিয়াশি সাতাশি আটাশি উননব্বই নব্বই একানব্বই বিরানব্বই তিরানব্বই চুরানব্বই পঁচানব্বই "
         "ছিয়ানব্বই সাতানব্বই আটানব্বই নিরানব্বই").split()


def number_to_bengali(n: int) -> str:
    if n < 100:
        return _ONES[n]
    if 1100 <= n <= 1999 and n % 100:  # years: ১৮৫৭ -> আঠারোশো সাতান্ন
        return f"{_ONES[n // 100]}শো {_ONES[n % 100]}"
    parts = []
    for div, word in ((10_000_000, "কোটি"), (100_000, "লাখ"), (1000, "হাজার"), (100, "শো")):
        if n >= div:
            q, n = divmod(n, div)
            parts.append(f"{number_to_bengali(q)}{'' if word == 'শো' else ' '}{word}")
    if n:
        parts.append(_ONES[n])
    return " ".join(parts)


def normalise_for_tts(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789"))
    text = re.sub(r"\d+", lambda m: number_to_bengali(int(m.group())) if len(m.group()) < 9 else m.group(), text)
    text = text.replace(" —", "—").replace("—", "; ").replace("–", ", ").replace("…", "। ").replace("...", "। ")
    text = re.sub(r"[\"“”‘’`*#_]", "", text)
    text = re.sub(r"\s+([,;])", r"\1", text)
    text = re.sub(r",\s*,", ",", text)
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------------------
# audio helpers
# ---------------------------------------------------------------------------
def _to_float(path: Path) -> np.ndarray:
    """Decode any audio file to mono float32 at 48 kHz, trimming leading/trailing silence."""
    pcm = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
         "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
         "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768


def _write_wav(path: Path, data: np.ndarray, sr: int = SR):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(data, -1, 1) * 32767).astype(np.int16).tobytes())


def _pcm_to_file(raw: bytes, sr: int, path: Path):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(raw)


# ---------------------------------------------------------------------------
# engines: each takes (sentence, cfg, tmp_path) and writes an audio file there
# ---------------------------------------------------------------------------
def e_google_chirp(text, cfg, out: Path):
    key = os.environ.get("GOOGLE_TTS_API_KEY")
    if not key:
        raise EngineUnavailable("GOOGLE_TTS_API_KEY not set")
    t = cfg["tts"]
    body = {"input": {"text": text},
            "voice": {"languageCode": "bn-IN", "name": t.get("chirp_voice", "bn-IN-Chirp3-HD-Charon")},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000,
                            "speakingRate": t.get("chirp_rate", 0.95)}}
    for attempt in range(4):
        r = requests.post(f"https://texttospeech.googleapis.com/v1/text:synthesize?key={key}", json=body, timeout=120)
        if r.status_code in (429, 500, 503):
            import time
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code == 400 and "speakingRate" in r.text:
            body["audioConfig"].pop("speakingRate", None)
            continue
        r.raise_for_status()
        out.write_bytes(base64.b64decode(r.json()["audioContent"]))  # WAV with header
        return
    raise RuntimeError(f"google tts failed: {r.status_code} {r.text[:200]}")


def e_gemini(text, cfg, out: Path):
    # separate secret on purpose: GEMINI_API_KEY (used for the script) has a tiny free TTS quota,
    # and a daily video needs ~200 TTS calls, so only use Gemini TTS when a key is given for it.
    key = os.environ.get("GEMINI_TTS_API_KEY")
    if not key:
        raise EngineUnavailable("GEMINI_TTS_API_KEY not set")
    t = cfg["tts"]
    prompt = (f"{t.get('gemini_style', 'Narrate in a warm, deep, cinematic Bengali storytelling voice')}: {text}")
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {
                                     "voiceName": t.get("gemini_voice", "Charon")}}}}}
    import time
    for attempt in range(4):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/"
                          f"{t.get('gemini_model', 'gemini-2.5-flash-preview-tts')}:generateContent",
                          headers={"x-goog-api-key": key}, json=body, timeout=180)
        if r.status_code in (429, 500, 503):
            time.sleep(15 * (attempt + 1))
            continue
        r.raise_for_status()
        part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
        rate = int(re.search(r"rate=(\d+)", part.get("mimeType", "")).group(1)) if "rate=" in part.get("mimeType", "") else 24000
        _pcm_to_file(base64.b64decode(part["data"]), rate, out)
        return
    raise RuntimeError(f"gemini tts failed: {r.status_code} {r.text[:200]}")


@lru_cache(maxsize=2)
def _vits_model(repo: str):
    try:
        from huggingface_hub import hf_hub_download
        from TTS.utils.synthesizer import Synthesizer
    except ImportError as e:
        raise EngineUnavailable(f"coqui-tts / huggingface_hub not installed: {e}") from e
    ckpt_name = "best_model.pth"
    try:
        ckpt = hf_hub_download(repo, ckpt_name)
    except Exception:  # noqa: BLE001 - some repos name it differently
        ckpt = hf_hub_download(repo, "pytorch_model.pth")
    conf = hf_hub_download(repo, "config.json")
    syn = Synthesizer(tts_checkpoint=ckpt, tts_config_path=conf, use_cuda=False)
    vocab = set(syn.tts_config.characters.characters) | set(syn.tts_config.characters.punctuations) | {" "}
    return syn, vocab


def e_vits(text, cfg, out: Path):
    t = cfg["tts"]
    syn, vocab = _vits_model(t.get("vits_repo", "SYSPIN/vits_Bengali_Male"))
    clean = "".join(c for c in text if c in vocab)  # never let the model silently drop letters mid-word
    m = syn.tts_model
    # slightly slower and a bit more expressive than the training defaults: better for storytelling
    m.length_scale = t.get("vits_length_scale", 1.1)
    m.inference_noise_scale = t.get("vits_noise_scale", 0.6)
    m.inference_noise_scale_dp = t.get("vits_noise_scale_dp", 0.8)
    wav = syn.tts(clean, split_sentences=False)
    _write_wav(out, np.asarray(wav, np.float32), syn.output_sample_rate)


def e_edge(text, cfg, out: Path):
    import edge_tts

    t = cfg["tts"]

    async def run():
        await edge_tts.Communicate(text, t.get("edge_voice", "bn-IN-BashkarNeural"),
                                   rate=t.get("edge_rate", "-4%"), pitch=t.get("edge_pitch", "+0Hz")).save(str(out))

    for attempt in range(4):
        try:
            asyncio.run(run())
            if out.stat().st_size > 1500:
                return
        except Exception as e:  # noqa: BLE001
            log.warning("edge-tts attempt %d: %s", attempt + 1, e)
    raise RuntimeError("edge-tts failed")


def e_gtts(text, cfg, out: Path):
    from gtts import gTTS

    gTTS(text=text, lang="bn").save(str(out))


# --- ElevenLabs (eleven_v4): one voice per character, from tools/longform/cast.json ---
_CAST_FILE = Path(__file__).resolve().parents[1] / "tools" / "longform" / "cast.json"


@lru_cache(maxsize=1)
def _eleven_cast() -> dict:
    return {k: v["voice_id"] for k, v in json.loads(_CAST_FILE.read_text()).items()} if _CAST_FILE.exists() else {}


@lru_cache(maxsize=1)
def _eleven_fx() -> dict:
    return {k: v.get("fx", {}) for k, v in json.loads(_CAST_FILE.read_text()).items()} if _CAST_FILE.exists() else {}


def _ghost_fx(audio: np.ndarray, sr: int = SR) -> np.ndarray:
    """Lower, slower and hollow: pitch down ~8% by resampling, then two faint echoes."""
    n = int(len(audio) / 0.92)
    low = np.interp(np.linspace(0, len(audio) - 1, n), np.arange(len(audio)), audio).astype(np.float32)
    out = np.concatenate([low, np.zeros(int(0.45 * sr), np.float32)])
    for d, g in ((0.11, 0.32), (0.23, 0.18), (0.37, 0.09)):
        k = int(d * sr)
        out[k:k + len(low)] += g * low
    return out / max(1.0, float(np.abs(out).max()) / 0.95)


TONES = {"scared", "crying", "whispers", "sad", "angry", "shouting", "laughing", "excited", "nervous", "tired",
         "softly"}


def _role_fx(path: Path, fx: dict):
    """Per-character effect from cast.json, e.g. {"pitch_st": 2} (formants follow: sounds younger/smaller)."""
    st = float(fx.get("pitch_st", 0))
    if not st:
        return
    tmp = path.with_suffix(".fx.wav")
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-af",
                        f"rubberband=pitch={2 ** (st / 12):.5f}:formant={fx.get('formant', 'shifted')}", str(tmp)],
                       capture_output=True, text=True)
    if r.returncode == 0 and tmp.exists():
        tmp.replace(path)
    else:  # never lose the episode's voice over an effect: keep the plain take
        log.warning("voice effect skipped (ffmpeg rubberband): %s", r.stderr[-200:])


_TAKES = Path(__file__).resolve().parents[1] / "tools" / "longform" / "voice_takes"
_TAKES_USED: set[Path] = set()


def take_key(voice_id: str, model: str, text: str) -> str:
    return hashlib.sha1(f"{voice_id}|{model}|{text}".encode()).hexdigest()[:16]


def _bought_take(voice_id: str, model: str, text: str) -> Path | None:
    """A line already recorded through the ElevenLabs connector (voice_takes.py). A retry of a bad take gets a new one."""
    f = next(iter(sorted(_TAKES.glob(f"*/{take_key(voice_id, model, text)}.mp3"))), None)
    if f is None or f in _TAKES_USED:
        return None
    _TAKES_USED.add(f)
    return f


def e_eleven(text, cfg, out: Path, role: str | None = None, tone: str | None = None):
    t = cfg["tts"].get("eleven", {})
    cast = _eleven_cast()
    role = role if role in cast else "NARRATOR"
    if role not in cast:
        raise EngineUnavailable("no ElevenLabs cast (tools/longform/cast.json)")
    narr = role == "NARRATOR"
    vs = {"stability": t.get("stability", 0.5), "similarity_boost": t.get("similarity", 0.8),
          "speed": t.get("character_speed", 0.95), "use_speaker_boost": True}
    if narr:  # tuned against the library preview the owner chose (speaker similarity 0.81 vs 0.79)
        vs.update({"stability": t.get("narrator_stability", 0.7), "similarity_boost": t.get("narrator_similarity", 0.9),
                   "speed": t.get("speed", 0.95)})
    if tone and tone in TONES:  # ElevenLabs v3/v4 audio tag: acted, not read aloud
        text = f"[{tone}] {text}"
    body = {"text": text, "model_id": t.get("model", "eleven_v4"), "language_code": "bn", "voice_settings": vs}

    def finish():
        _role_fx(out, _eleven_fx().get(role, {}))
        if role in ("GHOST",) or role in t.get("fx_ghost", []):
            _write_wav(out, _ghost_fx(_to_float(out)))

    if take := _bought_take(cast[role], body["model_id"], text):
        _write_wav(out, _to_float(take))
        return finish()
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise EngineUnavailable("ELEVENLABS_API_KEY not set")
    import time
    for attempt in range(5):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{cast[role]}", json=body, timeout=300,
                          headers={"xi-api-key": key}, params={"output_format": "pcm_24000"})
        if r.status_code in (429, 500, 502, 503):
            time.sleep(6 * (attempt + 1))
            continue
        if r.status_code == 400 and "language_code" in r.text and "language_code" in body:
            body.pop("language_code")
            continue
        if r.status_code in (401, 402, 403) or (r.status_code == 400 and "quota" in r.text):
            raise EngineUnavailable(f"elevenlabs {r.status_code}: {r.text[:200]}")
        r.raise_for_status()
        _pcm_to_file(r.content, 24000, out)
        return finish()
    raise RuntimeError(f"elevenlabs failed: {r.status_code} {r.text[:200]}")


def _speaker_spans(scene, cast_map: dict) -> list[tuple[str, str, str | None]]:
    """Cut narration_bn at each "lines" entry ({"who": character or role, "say": exact substring})."""
    text, spans, pos = scene["narration_bn"], [], 0
    for ln in scene.get("lines", []):
        i = text.find(ln["say"], pos)
        if i < 0:
            log.warning("scene %s: line not found in narration: %s", scene.get("id"), ln["say"][:40])
            continue
        if text[pos:i].strip():
            spans.append((text[pos:i].strip(), "NARRATOR", None))
        spans.append((ln["say"].strip(), cast_map.get(ln["who"], ln["who"]), ln.get("tone")))
        pos = i + len(ln["say"])
    if text[pos:].strip():
        spans.append((text[pos:].strip(), "NARRATOR", None))
    return spans


# --- Maya 2 Native on a remote GPU: every sentence of a video goes in ONE batch ---
#   maya_kaggle: free Kaggle T4 (bvg/maya_kaggle.py), no credit card; maya_modal: Modal (bvg/modal_maya.py)
_PREFETCH: dict[tuple[str, str], list[bytes]] = {}  # (engine, spoken text) -> takes of int16 mono PCM @ 24 kHz


def _maya_modal_remote(texts: list[str], cfg, seed: int = 7) -> dict[str, list[bytes]]:
    if not (os.environ.get("MODAL_TOKEN_ID") and os.environ.get("MODAL_TOKEN_SECRET")):
        raise EngineUnavailable("MODAL_TOKEN_ID / MODAL_TOKEN_SECRET not set")
    try:
        import modal
    except ImportError as e:
        raise EngineUnavailable("modal package not installed") from e
    t = cfg["tts"]
    maya = modal.Cls.from_name(t.get("maya_app", "bvg-maya-tts"), "Maya")()
    log.info("Maya 2 (%s) on Modal: %d sentences", t.get("maya_voice", "Siddhant"), len(texts))
    pcm = maya.synth.remote(texts, voice=t.get("maya_voice", "Siddhant"), lang="bn", seed=seed)
    return {x: [p] for x, p in zip(texts, pcm)}


def _maya_kaggle_remote(texts: list[str], cfg, seed: int = 7) -> dict[str, list[bytes]]:
    from . import maya_kaggle as mk

    t = cfg["tts"]
    try:  # two takes per sentence: a retry of an implausible clip uses the spare instead of another GPU run
        return mk.synth(texts, voice=t.get("maya_voice", "Siddhant"), seed=seed, takes=int(t.get("maya_takes", 2)),
                        slug=t.get("maya_kaggle_slug", "bvg-maya-tts"), wait_minutes=int(t.get("maya_kaggle_wait_minutes", 180)))
    except mk.KaggleUnavailable as e:
        raise EngineUnavailable(str(e)) from e


def _maya_cpu_remote(texts: list[str], cfg, seed: int = 7) -> dict[str, list[bytes]]:
    """Maya on this machine's CPU (bvg/maya_cpu.py) in its own venv: MAYA_PYTHON, else this interpreter."""
    import sys
    import tempfile

    py = os.environ.get("MAYA_PYTHON") or sys.executable
    root = Path(__file__).resolve().parents[1]
    chk = subprocess.run([py, "-c", "import maya3, torch, transformers"], capture_output=True, text=True, cwd=root)
    if chk.returncode:
        raise EngineUnavailable(f"maya3 not installed for {py}")
    t = cfg["tts"]
    with tempfile.TemporaryDirectory(prefix="maya_cpu_") as d:
        job = Path(d) / "job.json"
        job.write_text(json.dumps({"texts": texts, "voice": t.get("maya_voice", "Siddhant"), "seed": seed,
                                   "batch": int(t.get("maya_cpu_batch", 8))}, ensure_ascii=False))
        log.info("Maya 2 (%s) on CPU: %d sentences", t.get("maya_voice", "Siddhant"), len(texts))
        subprocess.run([py, "-m", "bvg.maya_cpu", str(job), str(Path(d) / "out")], check=True, cwd=root)
        res = {}
        for i, x in enumerate(texts):
            with wave.open(str(Path(d) / "out" / f"{i}.wav")) as w:  # 16-bit mono 24 kHz
                res[x] = [w.readframes(w.getnframes())]
        return res


_MAYA_REMOTE = {"maya_cpu": _maya_cpu_remote, "maya_modal": _maya_modal_remote, "maya_kaggle": _maya_kaggle_remote}


def _maya_prefetch_for(engine):
    def prefetch(texts: list[str], cfg):
        todo = [x for x in dict.fromkeys(texts) if (engine, x) not in _PREFETCH]
        if todo:
            for x, takes in _MAYA_REMOTE[engine](todo, cfg).items():
                _PREFETCH[(engine, x)] = list(takes)
    return prefetch


def _maya_engine(engine):
    def synth_one(text, cfg, out: Path):
        takes = _PREFETCH.get((engine, text))
        if takes:
            raw = takes.pop(0) if len(takes) > 1 else takes[0]  # a retry gets the next take
        elif engine in ("maya_modal", "maya_cpu"):  # regenerate this sentence alone with a fresh seed
            raw = _MAYA_REMOTE[engine]([text], cfg, seed=int.from_bytes(os.urandom(2), "big"))[text][0]
        else:
            raise RuntimeError(f"{engine}: sentence missing from the batch")
        if not raw:
            raise RuntimeError(f"{engine}: empty audio")
        _pcm_to_file(raw, 24000, out)
    return synth_one


ENGINES = {"maya_cpu": _maya_engine("maya_cpu"), "maya_kaggle": _maya_engine("maya_kaggle"), "maya_modal": _maya_engine("maya_modal"), "google_chirp": e_google_chirp, "gemini": e_gemini, "vits": e_vits,
           "eleven": e_eleven, "edge": e_edge, "gtts": e_gtts}
BATCH_PREFETCH = {e: _maya_prefetch_for(e) for e in _MAYA_REMOTE}


# ---------------------------------------------------------------------------
def _voice_id(engine: str, cfg) -> str:
    t = cfg["tts"]
    return {"maya_cpu": t.get("maya_voice", "Siddhant"), "maya_modal": t.get("maya_voice", "Siddhant"), "maya_kaggle": t.get("maya_voice", "Siddhant"), "google_chirp": t.get("chirp_voice", ""), "gemini": t.get("gemini_voice", ""),
            "eleven": json.dumps(t.get('eleven', {}), sort_keys=True),
            "vits": f"{t.get('vits_repo', '')}:{t.get("vits_length_scale", 1.1)}",
            "edge": f"{t.get('edge_voice', '')}{t.get('edge_rate', '')}", "gtts": "bn"}[engine]


def _pacing(cfg) -> dict:
    """Storytelling pauses (seconds). Natural-prosody engines (Chirp/Gemini) pause at commas by themselves;
    VITS barely does (~0.1 s), so for it clauses are voiced separately with a real hold between them."""
    p = {"sentence": 0.65, "question": 0.8, "clause": 0.3, "semicolon": 0.42, "min_clause_words": 3,
         "split_clauses": ["vits", "gtts"]}
    p.update(cfg["tts"].get("pauses", {}))
    return p


def _phrases(spoken: str, engine: str, pc: dict) -> list[str]:
    """Split a sentence at , ; : into clauses (punctuation kept, so the voice keeps a rising 'continuing' tone)."""
    if engine not in pc["split_clauses"]:
        return [spoken]
    parts = [x for x in re.split(r"(?<=[,;:])\s+", spoken) if x.strip()]
    out: list[str] = []
    for x in parts:  # don't strand one- or two-word fragments: glue them to the neighbour
        if out and (len(out[-1].split()) < pc["min_clause_words"] or len(x.split()) < pc["min_clause_words"]):
            out[-1] = f"{out[-1]} {x}"
        else:
            out.append(x)
    return out


def _gap_after(text: str, pc: dict, end_of_sentence: bool) -> float:
    last = text.rstrip()[-1:] if text.strip() else ""
    if end_of_sentence and last in ",;:":
        return pc["clause"] + 0.05
    if end_of_sentence:
        return pc["question"] if last in "?!" else pc["sentence"]
    return pc["semicolon"] if last in ";:" else pc["clause"]


def _voice(engine, spoken, cfg, tmp: Path, label: str, role=None) -> np.ndarray:
    role, tone = role if isinstance(role, tuple) else (role, None)
    for attempt in range(4):  # VITS sampling occasionally collapses to silence/garble: just resample
        if role:
            ENGINES[engine](spoken, cfg, tmp, role=role, tone=tone)
        else:
            ENGINES[engine](spoken, cfg, tmp)
        audio = _to_float(tmp)
        tmp.unlink(missing_ok=True)
        cps = len(spoken) / max(len(audio) / SR, 1e-3)
        if len(audio) >= SR * 0.25 and (3 if role == "GHOST" else 5) <= cps <= 28:
            fade = min(len(audio) // 4, int(0.012 * SR))  # no clicks at the trimmed edges
            audio = audio.copy()
            audio[:fade] *= np.linspace(0, 1, fade)
            audio[-fade:] *= np.linspace(1, 0, fade)
            return audio
        log.info("%s: implausible audio for %s (%.2fs, %.0f chars/s), retrying", engine, label, len(audio) / SR, cps)
    raise RuntimeError(f"{engine}: no usable audio for {label}")


def _scene_files(scene, engine: str, cfg, outdir: Path) -> tuple[str, Path, Path]:
    pc = _pacing(cfg)
    lines = ""
    if engine == "eleven":  # only the voices this scene uses: a cast change re-voices just those scenes
        cast, vc = _eleven_cast(), cfg.get("_voice_cast", {})
        roles = ["NARRATOR"] + [vc.get(ln["who"], ln["who"]) for ln in scene.get("lines", [])]
        lines = json.dumps([scene.get("lines", []), [(r, cast.get(r), _eleven_fx().get(r)) for r in roles]],
                           ensure_ascii=False)
    key = hashlib.sha1(f"{engine}|{_voice_id(engine, cfg)}|{json.dumps(pc, sort_keys=True)}|{lines}|"
                       f"{normalise_for_tts(scene['narration_bn'])}".encode()).hexdigest()[:16]
    return key, outdir / f"tts_{key}.wav", outdir / f"tts_{key}.json"


def _scene_phrases(scene, engine: str, cfg) -> list[list[str]]:
    """Per sentence: (original sentence, [spoken phrases])."""
    pc = _pacing(cfg)
    text = scene["narration_bn"]
    sents = [x for x in (tu.sentences(text) or [text]) if re.search(r"[\u0980-\u09FF]", normalise_for_tts(x))]
    return [(x, _phrases(normalise_for_tts(x), engine, pc)) for x in sents]


def _scene_units(scene, engine: str, cfg) -> list[tuple[str, list[str], str | None]]:
    """(sentence, phrases, speaker role). Only ElevenLabs gives characters their own voices."""
    if engine != "eleven":
        return [(x, phs, None) for x, phs in _scene_phrases(scene, engine, cfg)]
    out = []
    for span, role, tone in _speaker_spans(scene, cfg.get("_voice_cast", {})):  # one call per speaker turn
        if re.search(r"[\u0980-\u09FF]", normalise_for_tts(span)):
            out.append((span, [normalise_for_tts(span)], (role, tone)))
    return out


def _synth_scene(scene, engine: str, cfg, outdir: Path) -> dict:
    pc = _pacing(cfg)
    key, wav, meta = _scene_files(scene, engine, cfg, outdir)
    if wav.exists() and meta.exists():
        return json.loads(meta.read_text())
    pieces, bounds, t = [], [], 0.0
    sp = _scene_units(scene, engine, cfg)
    sents = [x for x, _, _ in sp]
    for k, (sent, phrases, role) in enumerate(sp):
        start = t
        for j, ph in enumerate(phrases):
            audio = _voice(engine, ph, cfg, outdir / f"tmp_{key}_{k}_{j}.audio", f"sentence {k}.{j}", role)
            pieces.append(audio)
            t += len(audio) / SR
            last_of_sentence = j == len(phrases) - 1
            if last_of_sentence and k == len(sents) - 1:
                break  # the scene gap in the timeline follows
            gap = _gap_after(sent if last_of_sentence else ph, pc, last_of_sentence)
            if last_of_sentence:
                bounds.append({"start": round(start, 3), "end": round(t, 3), "text": sent})
            pieces.append(np.zeros(int(gap * SR), np.float32))
            t += gap
        else:
            continue
        bounds.append({"start": round(start, 3), "end": round(t, 3), "text": sent})
    data = np.concatenate(pieces)
    _write_wav(wav, data)
    info = {"wav": str(wav), "duration": len(data) / SR, "engine": engine, "sentences": bounds}
    meta.write_text(json.dumps(info, ensure_ascii=False))
    return info


def synthesize(script, cfg, outdir: Path, only_ids: set[int] | None = None):
    """Voice every scene with the first engine that can do ALL of them (consistent voice)."""
    outdir.mkdir(parents=True, exist_ok=True)
    chain = cfg["tts"].get("engines", ["vits", "edge", "gtts"])
    cfg = {**cfg, "_voice_cast": script.get("voice_cast", {})}
    if script.get("tts_engine") in chain:  # keep the voice already used for this video
        chain = chain[chain.index(script["tts_engine"]):]
    for engine in chain:
        if engine not in ENGINES:
            continue
        scenes = [s for s in script["scenes"] if only_ids is None or s["id"] in only_ids
                  or s.get("audio", {}).get("engine") != engine]
        try:
            if engine in BATCH_PREFETCH:  # remote GPU engines: one call for every uncached sentence
                todo = [ph for sc in scenes if not _scene_files(sc, engine, cfg, outdir)[1].exists()
                        for _, phs in _scene_phrases(sc, engine, cfg) for ph in phs]
                if todo:
                    BATCH_PREFETCH[engine](todo, cfg)
            for s in scenes:
                s["audio"] = _synth_scene(s, engine, cfg, outdir)
            script["tts_engine"] = engine
            log.info("narration voiced with %s (%d scenes synthesised/cached)", engine, len(scenes))
            return
        except EngineUnavailable as e:
            log.info("TTS engine %s unavailable: %s", engine, e)
        except Exception as e:  # noqa: BLE001
            log.warning("TTS engine %s failed (%s) – re-voicing the whole video with the next engine", engine, e)
    raise RuntimeError("no TTS engine could voice the script (ElevenLabs only: check the ElevenLabs credits)")
