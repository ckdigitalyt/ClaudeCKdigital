"""Images for a long-form video with consistent characters: Cloudflare Workers AI FLUX.2 [klein] 4B.

    python tools/longform/images_cf.py SPEC.json OUTDIR [--only id,id,...] [--force]

1. Each character in spec["characters"] gets a reference portrait (OUTDIR/chars/<NAME>.png), made once.
2. Every shot is generated with the portraits of the characters in it as reference images (up to 4), so
   faces and costumes stay the same across the video; the channel style string goes into every prompt.
Free tier: 10,000 neurons/day. One 1536x1024 shot with references costs about 160-180 neurons.
Needs CF_ACCOUNT_ID and CF_API_TOKEN (a token with the Workers AI permission).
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
    if "scenes" in spec:  # episode file: shots live inside the scenes
        spec["shots"] = [sh for sc in spec["scenes"] for sh in sc.get("shots", [])]
    (out / "chars").mkdir(parents=True, exist_ok=True)
    made = 0
    for name, desc in chars.items():
        f = out / "chars" / f"{name}.png"
        if f.exists() and not (force and only and name in only):
            continue
        print("character", name, flush=True)
        base = spec.get("char_base", {}).get(name)  # same person in another outfit: build from that portrait
        lead = f"Image 1 shows the same person; keep her face exactly. " if base else ""
        img = run(f"{lead}Character reference portrait, upper body, facing the viewer, plain warm ochre background. "
                  f"{desc}. Style: {style}", [out / "chars" / f"{base}.png"] if base else [], 768, 768)
        img.save(f)
        made += 1
    for sh in spec["shots"]:
        f = out / f"{sh['id']}.jpg"
        if only is not None and sh["id"] not in only:
            continue
        if f.exists() and not force:
            continue
        names = sh.get("chars", [])
        refs = [out / "chars" / f"{n}.png" for n in names]
        if names:
            who = " ".join(f"Image {i + 1} shows {chars[n].split(',')[0]}." for i, n in enumerate(names))
            prompt = (f"{who} Scene: {sh['p']}. Keep each person's face, hair and features exactly as in their reference "
                      f"image; clothing as in the reference unless the scene says otherwise. Style: {style}")
        else:
            prompt = f"Scene: {sh['p']}. Style: {style}"
        print("shot", sh["id"], f"({len(refs)} refs)", flush=True)
        try:
            run(prompt, refs, 1536, 1024).save(f, quality=94)
            made += 1
        except Exception as e:  # noqa: BLE001
            print("  FAILED", sh["id"], e, flush=True)
    print(f"done: {made} images generated", flush=True)


if __name__ == "__main__":
    main()
