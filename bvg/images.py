"""Scene illustration with free text-to-image providers + quality checks.

Providers (first configured one that succeeds wins, per image):
  pollinations_key  - Pollinations FLUX with a free account key (POLLINATIONS_TOKEN), best free quality
  cloudflare        - Cloudflare Workers AI FLUX-1-schnell (CF_ACCOUNT_ID + CF_API_TOKEN; free daily quota)
  huggingface       - HF Inference FLUX.1-schnell (HF_TOKEN; small free monthly credit)
  pollinations_free - keyless Pollinations (lower quality, watermark is cropped off)
  placeholder       - last resort painted gradient so the pipeline never stops (QA flags it)
"""
from __future__ import annotations

import base64
import hashlib
import io
import logging
import json
import os
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import requests
from PIL import Image, ImageEnhance, ImageFilter

log = logging.getLogger("bvg.images")
WORK_W, WORK_H = 2304, 1296  # 1.2x 1080p: headroom for Ken Burns motion


class ImageFail(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# providers: each returns (PIL.Image, provider_name) or raises / returns None if unconfigured
# ---------------------------------------------------------------------------
def _get_image(resp: requests.Response) -> Image.Image:
    resp.raise_for_status()
    ctype = resp.headers.get("content-type", "")
    if "image" not in ctype:
        raise ImageFail(f"non-image response {ctype}: {resp.text[:200]}")
    return Image.open(io.BytesIO(resp.content)).convert("RGB")


def p_pollinations_key(prompt, seed, cfg):
    key = os.environ.get("POLLINATIONS_TOKEN")
    if not key:
        return None
    url = "https://gen.pollinations.ai/image/" + urllib.parse.quote(prompt[:1800])
    params = {"model": "flux", "width": 1344, "height": 768, "seed": seed, "nologo": "true",
              "enhance": "false", "negative_prompt": cfg["images"]["negative"]}
    r = requests.get(url, params=params, headers={"Authorization": f"Bearer {key}"}, timeout=180)
    return _get_image(r)


def p_cloudflare(prompt, seed, cfg):
    acc, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not (acc and tok):
        return None
    import sys as _sys  # owner allows no Cloudflare charges: share the free-budget counter with images_cf
    _sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
    import images_cf as _ic
    import datetime as _dt
    days = _ic._usage()
    if days is None or not _ic.allowed(days, _dt.datetime.now(_dt.timezone.utc).date(), 60):
        return None
    _ic._usage(60)
    r = requests.post(
        f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell",
        headers={"Authorization": f"Bearer {tok}"},
        json={"prompt": prompt[:2000], "steps": 8, "seed": seed},
        timeout=180,
    )
    r.raise_for_status()
    data = r.json()
    img_b64 = (data.get("result") or {}).get("image")
    if not img_b64:
        raise ImageFail(f"cloudflare: no image in response {str(data)[:200]}")
    return Image.open(io.BytesIO(base64.b64decode(img_b64))).convert("RGB")


def p_huggingface(prompt, seed, cfg):
    tok = os.environ.get("HF_TOKEN")
    if not tok:
        return None
    r = requests.post(
        "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell",
        headers={"Authorization": f"Bearer {tok}", "Accept": "image/png"},
        json={"inputs": prompt[:2000], "parameters": {"width": 1344, "height": 768, "seed": seed,
                                                       "num_inference_steps": 4}},
        timeout=180,
    )
    return _get_image(r)


def p_pollinations_free(prompt, seed, cfg):
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt[:1500])
    params = {"width": 1280, "height": 720, "seed": seed, "nologo": "true", "model": "flux",
              "negative_prompt": " ".join(cfg["images"]["negative"].split())}
    r = requests.get(url, params=params, timeout=180)
    img = _get_image(r)
    return strip_frame(img)


PROVIDERS = {
    "pollinations_key": p_pollinations_key,
    "cloudflare": p_cloudflare,
    "huggingface": p_huggingface,
    "pollinations_free": p_pollinations_free,
}


# ---------------------------------------------------------------------------
# post-processing
# ---------------------------------------------------------------------------
def strip_frame(img: Image.Image) -> Image.Image:
    """Remove the decorative border + bottom-right watermark that keyless images carry."""
    a = np.asarray(img.convert("L"), dtype=np.float32)
    h, w = a.shape

    def edge(means, stds, n):
        # walk inwards while the row/col looks like border: flat (low std) or far from the interior tone
        inner = np.median(means[n // 4: 3 * n // 4])
        i = 0
        while i < n * 0.12 and (abs(means[i] - inner) > 25 or stds[i] < 12):
            i += 1
        return i

    rm, rs = a.mean(axis=1), a.std(axis=1)
    cm, cs = a.mean(axis=0), a.std(axis=0)
    top, left = edge(rm, rs, h), edge(cm, cs, w)
    bottom, right = edge(rm[::-1], rs[::-1], h), edge(cm[::-1], cs[::-1], w)
    m = 0.05  # the keyless frame is textured and 2-5% thick: always shave it
    top, left = max(top, int(h * m)), max(left, int(w * m))
    right = max(right, int(w * m))
    bottom = max(bottom, int(h * 0.09))  # frame + watermark strip
    return img.crop((left, top, w - right, h - bottom))


def cover(img: Image.Image, w: int, h: int, y_bias: float = 0.45) -> Image.Image:
    sw, sh = img.size
    scale = max(w / sw, h / sh)
    nw, nh = round(sw * scale), round(sh * scale)
    img = img.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = int((nh - h) * y_bias)
    return img.crop((x, y, x + w, y + h))


def comic_stylize(img: Image.Image) -> Image.Image:
    """Unify look toward the bold-outline illustrated style of the reference channel."""
    a = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
    smooth = cv2.bilateralFilter(a, 7, 35, 35)
    gray = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    lines = cv2.Canny(gray, 50, 130)  # only real contours, not texture speckle
    lines = cv2.GaussianBlur(lines, (3, 3), 0).astype(np.float32) / 255.0
    ink = (smooth.astype(np.float32) * (1.0 - 0.55 * lines[..., None])).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(cv2.cvtColor(ink, cv2.COLOR_BGR2RGB))
    out = ImageEnhance.Color(out).enhance(1.35)
    out = ImageEnhance.Contrast(out).enhance(1.08)
    return out


def auto_exposure(img: Image.Image, target_mean: float = 112.0) -> Image.Image:
    """Lift dark/murky generations: gamma toward a target mean, then gentle local contrast."""
    a = np.asarray(img).astype(np.float32) / 255.0
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]).mean()
    if lum < target_mean / 255.0 * 0.85:
        gamma = np.log(target_mean / 255.0) / np.log(max(lum, 0.05))
        gamma = float(np.clip(gamma, 0.55, 1.0))
        a = a ** gamma
    out = (a * 255).clip(0, 255).astype(np.uint8)
    lab = cv2.cvtColor(out, cv2.COLOR_RGB2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(lab[..., 0])
    return Image.fromarray(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB))


def finish(img: Image.Image, stylize: bool) -> Image.Image:
    img = auto_exposure(img)
    if stylize:
        img = comic_stylize(img)
    img = cover(img, WORK_W, WORK_H)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))


def placeholder(prompt: str, seed: int) -> Image.Image:
    rng = np.random.default_rng(seed)
    c1, c2 = rng.integers(20, 120, 3), rng.integers(120, 230, 3)
    t = np.linspace(0, 1, WORK_H)[:, None, None]
    grad = (c1 * (1 - t) + c2 * t).astype(np.uint8)
    arr = np.repeat(grad, WORK_W, axis=1)
    noise = rng.normal(0, 6, arr.shape)
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))


# ---------------------------------------------------------------------------
# quality checks
# ---------------------------------------------------------------------------
def dhash(img: Image.Image, size: int = 8) -> int:
    g = np.asarray(img.convert("L").resize((size + 1, size), Image.BILINEAR), dtype=np.int16)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def image_stats(img: Image.Image) -> dict:
    g = np.asarray(img.convert("L").resize((480, 270)), dtype=np.float32)
    hsv = np.asarray(img.convert("HSV").resize((480, 270)), dtype=np.float32)
    lap = cv2.Laplacian(g, cv2.CV_32F).var()
    return {"mean": float(g.mean()), "std": float(g.std()), "sat": float(hsv[..., 1].mean()),
            "sharpness": float(lap)}


def check_image(img: Image.Image) -> list[str]:
    s = image_stats(img)
    problems = []
    if s["std"] < 18:
        problems.append(f"flat/blank image (std {s['std']:.1f})")
    if s["mean"] < 22:
        problems.append(f"too dark (mean {s['mean']:.0f})")
    if s["mean"] > 238:
        problems.append(f"too bright (mean {s['mean']:.0f})")
    if s["sharpness"] < 15:
        problems.append(f"blurry (laplacian var {s['sharpness']:.0f})")
    return problems


# ---------------------------------------------------------------------------
def build_prompt(scene, script, cfg) -> str:
    """Compact, scene-first prompt (free models truncate long prompts, so the scene must come early)."""
    era = script.get("era_en", "19th century Bengal")
    scene_txt = " ".join(scene["image_prompt_en"].split()[:42]).rstrip(".")
    lead = cfg["images"].get("style_prefix", "Colourful comic book illustration")
    return f"{lead}: {scene_txt}. {era}, Bengal, Bengali people in period clothing. {cfg['images']['style']}"


def vision_check(path: str, scene_text: str, era: str) -> list[str]:
    """Ask a free vision model (Gemini) whether the image fits the scene. [] = OK or unavailable."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return []
    img = Image.open(path).convert("RGB")
    img.thumbnail((768, 768))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    prompt = (f"This illustration is for a story set in {era}. Intended scene: {scene_text}\n"
              "Answer JSON {\"ok\": true/false, \"problems\": [..]}. ok=false only for real problems: clearly "
              "modern objects or clothing, wrong culture (e.g. European/East-Asian setting), romance or nudity, "
              "text/watermarks, collage of panels, badly deformed faces, or content unrelated to the scene.")
    body = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": "image/jpeg",
                                                                        "data": base64.b64encode(buf.getvalue()).decode()}}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for attempt in range(3):
        try:
            r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
                              headers={"x-goog-api-key": key}, json=body, timeout=90)
            if r.status_code == 429:
                time.sleep(20)
                continue
            r.raise_for_status()
            txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
            obj = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
            return [] if obj.get("ok", True) else [f"vision: {p}" for p in obj.get("problems", ["mismatch"])][:3]
        except Exception as e:  # noqa: BLE001 - advisory check; never block on API trouble
            log.warning("vision check failed: %s", e)
            time.sleep(3)
    return []


def _retry_after(exc) -> int | None:
    """Seconds to wait if the error is a rate limit (HTTP 402 free-limit / 429)."""
    resp = getattr(exc, "response", None)
    if resp is None or resp.status_code not in (402, 429):
        return None
    hdr = resp.headers.get("retry-after", "")
    m = re.search(r"(\d+)", hdr) or re.search(r"[Rr]etry after (\d+)", resp.text or "")
    return int(m.group(1)) + 1 if m else 20


def generate_one(prompt: str, out: Path, cfg, base_seed: int, avoid_hashes: list[int]) -> dict:
    icfg = cfg["images"]
    tried = []
    for attempt in range(icfg["max_attempts"]):
        seed = base_seed + attempt * 7919
        for name in icfg["providers"]:
            fn = PROVIDERS.get(name)
            if fn is None:
                continue
            img, waits = None, 0
            while True:
                try:
                    img = fn(prompt, seed, cfg)
                    break
                except Exception as e:  # noqa: BLE001
                    wait = _retry_after(e)
                    if wait is not None and waits < 40:  # rate limit: wait as told, not a failure
                        waits += 1
                        log.info("image provider %s rate-limited, waiting %ss", name, wait)
                        time.sleep(min(wait, 90))
                        continue
                    tried.append(f"{name}: {str(e)[:120]}")
                    log.warning("image provider %s failed (attempt %d): %s", name, attempt + 1, str(e)[:160])
                    time.sleep(3)
                    img = False
                    break
            if img is None or img is False:
                continue  # provider not configured / failed -> next provider
            stylize = icfg.get("stylize_free_tier", True) and name == "pollinations_free"
            img = finish(img, stylize)
            problems = check_image(img)
            h = dhash(img)
            if any(hamming(h, o) <= 5 for o in avoid_hashes):
                problems.append("near-duplicate of another scene")
            if problems and attempt < icfg["max_attempts"] - 1:
                tried.append(f"{name}: rejected {problems}")
                log.info("rejecting image %s from %s: %s", out.name, name, problems)
                break  # new seed
            img.save(out, quality=94)
            return {"path": str(out), "provider": name, "seed": seed, "hash": h,
                    "problems": problems, "attempts": attempt + 1, "stats": image_stats(img)}
    img = placeholder(prompt, base_seed)
    img.save(out, quality=94)
    return {"path": str(out), "provider": "placeholder", "seed": base_seed, "hash": dhash(img),
            "problems": ["placeholder used: all providers failed"], "attempts": icfg["max_attempts"],
            "errors": tried[-6:], "stats": image_stats(img)}


def generate_images(script, cfg, outdir: Path, only_ids: set[int] | None = None) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    keyed = any(os.environ.get(k) for k in ("POLLINATIONS_TOKEN", "CF_API_TOKEN", "HF_TOKEN"))
    workers = 3 if keyed else 1  # keyless Pollinations allows one request at a time per IP
    scenes = [s for s in script["scenes"] if only_ids is None or s["id"] in only_ids]
    existing = [s["image"]["hash"] for s in script["scenes"] if s.get("image") and
                (only_ids is None or s["id"] not in only_ids)]

    def job(scene):
        prompt = build_prompt(scene, script, cfg)
        seed = int(hashlib.sha1(prompt.encode()).hexdigest()[:8], 16) % 10_000_000 + scene.get("regen", 0) * 101
        key = hashlib.sha1(f"{prompt}|{seed}".encode()).hexdigest()
        out = outdir / f"img_{key[:16]}.jpg"  # content-addressed: survives scene renumbering
        meta = out.with_suffix(".json")
        if out.exists() and meta.exists():
            cached = json.loads(meta.read_text())
            if cached.get("key") == key and cached.get("provider") != "placeholder":
                return cached
        res = generate_one(prompt, out, cfg, seed, existing)
        meta.write_text(json.dumps({**res, "key": key}))
        existing.append(res["hash"])
        log.info("image %03d via %s %s", scene["id"], res["provider"], res["problems"] or "")
        return res

    with ThreadPoolExecutor(workers) as ex:
        for scene, res in zip(scenes, ex.map(job, scenes)):
            scene["image"] = res
