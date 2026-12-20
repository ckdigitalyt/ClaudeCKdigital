"""Pilot (owner, 20 Dec 2026): paint a few episode shots with FLUX.2 [klein] 9B on Cloudflare, beside the 4B pictures.

    python tools/longform/pilot_9b.py EPISODE.json IMGDIR OUTDIR s02,s04,...

Calls Cloudflare directly (no fallback to other services, so every 9B picture really is 9B) and counts each
picture in the shared spend counter at the 9B price. Writes OUTDIR/<id>_9b.jpg, <id>_4b.jpg and compare.jpg.
Not for videos: the 9B weights are under the FLUX Non-Commercial License unless Cloudflare's terms say otherwise.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import images_cf as cf  # noqa: E402

cf.MODEL = "@cf/black-forest-labs/flux-2-klein-9b"


def main():
    spec_path, img, out, ids = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4].split(",")
    out.mkdir(parents=True, exist_ok=True)
    spec = json.loads(spec_path.read_text())
    shots = {sh["id"]: sh for sc in spec["scenes"] for sh in sc["shots"] if not sh.get("reuse")}
    rows = []
    for i in ids:
        sh = shots[i]
        refs = [img / "chars" / f"{n}.png" for n in sh.get("chars", [])]
        w, h = sh.get("size", [1536, 1024])
        print("9b", i, f"({len(refs)} refs, ~{cf._neurons(w, h, len(refs))} neurons)", flush=True)
        try:
            new = cf.run_cf(cf.shot_prompt(sh, spec, img), refs, w, h)
        except Exception as e:  # noqa: BLE001
            print("  failed:", e, flush=True)
            if "cf" in cf.DEAD:
                break
            continue
        new.save(out / f"{i}_9b.jpg", quality=92)
        old = img / f"{i}.jpg"
        if old.exists():
            Image.open(old).save(out / f"{i}_4b.jpg", quality=92)
        rows.append((i, old if old.exists() else None, out / f"{i}_9b.jpg"))
    if rows:
        W, H = 768, 512
        sheet = Image.new("RGB", (2 * W, len(rows) * (H + 30)), (16, 16, 16))
        d = ImageDraw.Draw(sheet)
        for r, (i, a, b) in enumerate(rows):
            y = r * (H + 30)
            d.text((10, y + 8), f"{i}   left: 4B (in the video)   right: 9B pilot", fill=(255, 255, 255))
            for c, f in enumerate((a, b)):
                if f:
                    sheet.paste(Image.open(f).convert("RGB").resize((W, H)), (c * W, y + 30))
        sheet.save(out / "compare.jpg", quality=90)


if __name__ == "__main__":
    main()
