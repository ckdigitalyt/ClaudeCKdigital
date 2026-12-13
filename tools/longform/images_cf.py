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
Shots with no people and no props fall back to NVIDIA's free FLUX.2 klein endpoint when Cloudflare fails
and NVIDIA_API_KEY is set (text only there, max ~1 MP, upscaled; weaker on complex scenes).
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


def run(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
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
        spec["shots"] = [sh for sc in spec["scenes"] for sh in sc.get("shots", [])]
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
        print("shot", sh["id"], f"({len(refs)} refs)", flush=True)
        try:
            try:
                run(prompt, refs, 1536, 1024).save(f, quality=94)
            except Exception:
                if refs or not os.environ.get("NVIDIA_API_KEY"):
                    raise
                print("  Cloudflare failed (daily quota?): trying NVIDIA", flush=True)
                run_nvidia(f"{style}. {sh['p']}", 1536, 1024).save(f, quality=94)
            made += 1
        except Exception as e:  # noqa: BLE001
            print("  FAILED", sh["id"], e, flush=True)
    print(f"done: {made} images generated", flush=True)


if __name__ == "__main__":
    main()
