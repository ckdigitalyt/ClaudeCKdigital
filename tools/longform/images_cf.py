"""Images for a long-form video with consistent characters: Cloudflare Workers AI FLUX.2 [klein] 4B.

    python tools/longform/images_cf.py SPEC.json OUTDIR [--only id,id,...] [--force]

1. Each character in spec["characters"] gets a reference portrait (OUTDIR/chars/<NAME>.png), made once.
2. Every shot is generated with the portraits of the characters in it as reference images (up to 4), so
   faces and costumes stay the same across the video; the channel style string goes into every prompt.
Free tier: 10,000 neurons/day. One 1536x1024 shot with references costs about 160-180 neurons.
Needs CF_ACCOUNT_ID and CF_API_TOKEN (a token with the Workers AI permission).

Props: spec["props"] = {"TOPOR": {"img": "tools/longform/props/topor.jpg", "desc": "..."}}; a shot or a
character with "props": ["TOPOR"] also gets that object picture as a reference, so costume details that
text alone gets wrong (the groom's topor, the bride's shola mukut) come out right.
When Cloudflare's daily allowance runs out, the remaining images go to Pollinations' FLUX.2 [klein] 4B when
POLLINATIONS_API_KEY is set (same model, references supported, full size; free-tier pollen), then to the official FLUX.2 [klein] 4B
Hugging Face Space on ZeroGPU when HF_TOKEN is set: same model, reference images supported, max 1024 px wide
(upscaled), about 8 images a day on a free account. Shots with no people and no props can then fall back to
NVIDIA's FLUX.2 klein endpoint when NVIDIA_API_KEY is set (text only, ~1 MP; NVIDIA's free tier is for
development and testing, so leave the key unset for production runs).
"""
from __future__ import annotations

import base64
import io
import json
import os
import sys
import time
from pathlib import Path

import requests
from PIL import Image

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"
ROOT = Path(__file__).resolve().parents[2]
NV_URL = "https://ai.api.nvidia.com/v1/genai/black-forest-labs/flux.2-klein-4b"


def run_nvidia(prompt: str, w: int, h: int) -> Image.Image:
    """Text-to-image on NVIDIA (prompt max 800 chars, ~1 MP); upscaled to w x h."""
    key = os.environ["NVIDIA_API_KEY"]
    if prompt.startswith("Scene: ") and ". Style: " in prompt:  # NVIDIA weighs the start: put the style first
        scene, style = prompt[7:].rsplit(". Style: ", 1)
        prompt = f"{style}. {scene}"
    s = (1_040_000 / (w * h)) ** 0.5
    nw, nh = int(w * s) // 16 * 16, int(h * s) // 16 * 16
    last = None
    for attempt in range(6):
        try:
            r = requests.post(NV_URL, headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
                              json={"prompt": prompt[:800], "width": nw, "height": nh}, timeout=150)
            if r.ok:
                im = Image.open(io.BytesIO(base64.b64decode(r.json()["artifacts"][0]["base64"]))).convert("RGB")
                return im.resize((w, h), Image.LANCZOS)
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            if r.status_code in (401, 403, 422):
                break
        except Exception as e:  # noqa: BLE001
            last = str(e)
        print("  nvidia retry:", last, flush=True)
        time.sleep(6 + 6 * attempt)
    raise RuntimeError(last)


THUMB_STYLE = (". Cinematic 2D animated film still, extreme close-up, bright and clear even in a night scene, strong "
               "rim light on the face, saturated colour, high contrast, sharp detail on the face and eyes")
HF_SPACE = "black-forest-labs/FLUX.2-klein-4B"
DEAD: set[str] = set()  # providers whose daily allowance ran out during this run


def run_hf(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    """The official Klein 4B Space on free ZeroGPU (max 1024 a side); upscaled to w x h."""
    from gradio_client import Client, handle_file
    s = min(1024 / w, 1024 / h)
    nw, nh = int(w * s) // 32 * 32, int(h * s) // 32 * 32
    client = Client(HF_SPACE, token=os.environ["HF_TOKEN"], verbose=False)
    gallery = [{"image": handle_file(str(r)), "caption": None} for r in refs[:4]] or None
    last = None
    for attempt in range(3):
        try:
            res, _seed = client.predict(prompt=prompt, input_images=gallery, mode_choice="Distilled (4 steps)", seed=7,
                                        randomize_seed=False, width=nw, height=nh, num_inference_steps=4,
                                        guidance_scale=1.0, prompt_upsampling=False, api_name="/infer")
            path = res.get("path") if isinstance(res, dict) else res
            return Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS)
        except Exception as e:  # noqa: BLE001
            last = str(e)
            if "quota" in last.lower() or "limit" in last.lower():
                DEAD.add("hf")
                break
        print("  hf retry:", last[:200], flush=True)
        time.sleep(15 * (attempt + 1))
    raise RuntimeError(last)


def run_poll(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    """Pollinations' FLUX.2 klein 4B (OpenAI-style edits endpoint when there are references)."""
    key = os.environ["POLLINATIONS_API_KEY"]
    hdr = {"Authorization": f"Bearer {key}"}
    last = None
    for attempt in range(4):
        try:
            if refs:
                files = []
                for r in refs[:4]:
                    im = Image.open(r).convert("RGB")
                    im.thumbnail((768, 768))
                    buf = io.BytesIO()
                    im.save(buf, "PNG")
                    files.append(("image[]", (Path(r).stem + ".png", buf.getvalue(), "image/png")))
                files += [("model", (None, "klein")), ("prompt", (None, prompt)), ("size", (None, f"{w}x{h}"))]
                r = requests.post("https://gen.pollinations.ai/v1/images/edits", headers=hdr, files=files, timeout=240)
            else:
                r = requests.post("https://gen.pollinations.ai/v1/images/generations", headers=hdr, timeout=240,
                                  json={"model": "klein", "prompt": prompt, "size": f"{w}x{h}"})
            if r.ok:
                x = r.json()["data"][0]
                raw = base64.b64decode(x["b64_json"]) if x.get("b64_json") else requests.get(x["url"], timeout=120).content
                return Image.open(io.BytesIO(raw)).convert("RGB").resize((w, h), Image.LANCZOS)
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            if r.status_code in (401, 402, 403):
                DEAD.add("poll")
                break
        except Exception as e:  # noqa: BLE001
            last = str(e)
        print("  pollinations retry:", last, flush=True)
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(last)


def run(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    """Cloudflare first; once its allowance is gone, Pollinations, then the HF Space; then NVIDIA for shots without references."""
    errs = []
    if os.environ.get("IMAGES_PROVIDER") == "pollinations":
        DEAD.add("cf")
    if "cf" not in DEAD:
        try:
            return run_cf(prompt, refs, w, h)
        except Exception as e:  # noqa: BLE001
            errs.append(f"cloudflare: {e}")
    if os.environ.get("POLLINATIONS_API_KEY") and "poll" not in DEAD:
        print("  trying Pollinations", flush=True)
        try:
            return run_poll(prompt, refs, w, h)
        except Exception as e:  # noqa: BLE001
            errs.append(f"pollinations: {e}")
    if os.environ.get("HF_TOKEN") and "hf" not in DEAD:
        print("  trying the Hugging Face Space", flush=True)
        try:
            return run_hf(prompt, refs, w, h)
        except Exception as e:  # noqa: BLE001
            errs.append(f"hf: {e}")
    if not refs and os.environ.get("NVIDIA_API_KEY"):
        print("  trying NVIDIA", flush=True)
        return run_nvidia(prompt, w, h)
    raise RuntimeError(" | ".join(errs) or "no provider left")


def run_cf(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    acc, tok = os.environ["CF_ACCOUNT_ID"], os.environ["CF_API_TOKEN"]
    files = {}
    for i, r in enumerate(refs[:4]):
        im = Image.open(r).convert("RGB")
        im.thumbnail((512, 512))
        buf = io.BytesIO()
        im.save(buf, "PNG")
        files[f"input_image_{i}"] = (f"ref{i}.png", buf.getvalue(), "image/png")
    files.update({"prompt": (None, prompt), "width": (None, str(w)), "height": (None, str(h))})  # always multipart
    last = None
    for attempt in range(4):
        try:
            r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}",
                              headers={"Authorization": f"Bearer {tok}"}, files=files,
                              timeout=180)
            if r.status_code == 200:
                img = (r.json().get("result") or {}).get("image")
                if img:
                    return Image.open(io.BytesIO(base64.b64decode(img))).convert("RGB")
            last = f"HTTP {r.status_code}: {r.text[:300]}"
            if r.status_code == 429 or "4006" in r.text:  # daily neuron allowance used up
                DEAD.add("cf")
                break
            if r.status_code in (401, 403):
                break
        except Exception as e:  # noqa: BLE001
            last = str(e)
        print("  retry:", last, flush=True)
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(last)


def main():
    spec_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    force = "--force" in sys.argv
    spec = json.loads(spec_path.read_text())
    style, chars = spec["style"], spec.get("characters", {})
    props = spec.get("props", {})
    if "scenes" in spec:  # episode file: shots live inside the scenes
        spec["shots"] = [sh for sc in spec["scenes"] for sh in sc.get("shots", []) if not sh.get("reuse")]
    # thumbnail paintings (t1..t3): made for the feed, 16:9, more dramatic than the story frames
    spec["shots"] += [{**t, "size": [1600, 896], "thumb": True} for t in spec.get("thumb_art", [])]
    (out / "chars").mkdir(parents=True, exist_ok=True)
    made = 0
    wanted = {c for sh in spec["shots"] if only is None or sh["id"] in only for c in sh.get("chars", [])}
    if only:
        wanted |= {c for c in chars if c in only}
    for c in list(wanted):  # a portrait built from another needs that one first
        b = spec.get("char_base", {}).get(c)
        if b:
            wanted.add(b["from"] if isinstance(b, dict) and b["from"] in chars else b if isinstance(b, str) else c)
    for name, desc in chars.items():
        if name not in wanted:
            continue
        f = out / "chars" / f"{name}.png"
        if f.exists() and not (force and only and name in only):
            continue
        print("character", name, flush=True)
        base = spec.get("char_base", {}).get(name)  # same person in another outfit: build from that portrait
        if isinstance(base, dict):  # {"from": portrait, "props": [...], "edit": "what to change"}
            refs = [out / "chars" / f"{base['from']}.png"] + [ROOT / props[k]["img"] for k in base.get("props", [])]
            lead = "Image 1 shows the person. " + " ".join(
                f"Image {i + 2} shows {props[k]['desc']}." for i, k in enumerate(base.get("props", []))) + \
                f" {base['edit']} Keep the face, expression and everything else exactly as in image 1. "
        else:
            refs = [out / "chars" / f"{base}.png"] if base else []
            lead = "Image 1 shows the same person; keep her face exactly. " if base else ""
        img = run(f"{lead}Character reference portrait, upper body, facing the viewer, plain warm ochre background. "
                  f"{desc}. Style: {style}", refs, 768, 768)
        img.save(f)
        made += 1
    for sh in spec["shots"]:
        f = out / f"{sh['id']}.jpg"
        if only is not None and sh["id"] not in only:
            continue
        if f.exists() and not force:
            continue
        names = sh.get("chars", [])
        pnames = [k for k in sh.get("props", []) if k in props][: max(0, 4 - len(names))]
        refs = [out / "chars" / f"{n}.png" for n in names] + [ROOT / props[k]["img"] for k in pnames]
        if names or pnames:
            who = " ".join(f"Image {i + 1} shows {chars[n].split(',')[0]}." for i, n in enumerate(names))
            who += "".join(f" Image {len(names) + i + 1} shows {props[k]['desc']}." for i, k in enumerate(pnames))
            prompt = (f"{who} Scene: {sh['p']}. Keep each person's face, hair and features exactly as in their reference "
                      f"image; clothing as in the reference unless the scene says otherwise. Style: {style}")
        else:
            prompt = f"Scene: {sh['p']}. Style: {style}"
        if sh.get("thumb"):
            prompt = prompt.replace("Scene: ", "A YouTube thumbnail image. ", 1) + THUMB_STYLE
        print("shot", sh["id"], f"({len(refs)} refs)", flush=True)
        try:
            run(prompt, refs, *sh.get("size", [1536, 1024])).save(f, quality=94)
            made += 1
        except Exception as e:  # noqa: BLE001
            print("  FAILED", sh["id"], e, flush=True)
    print(f"done: {made} images generated", flush=True)


if __name__ == "__main__":
    main()
