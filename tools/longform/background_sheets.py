"""Enlarge the sky, horizon and far street of every outdoor picture (owner's rule: no poor picture in a public film).

    python tools/longform/background_sheets.py EPISODE PICTURE_DIR OUTDIR

PICTURE_DIR holds all the episode's pictures (sheets, with the retouched copies over them). Look at every sheet for electric
poles, wires, aerials, hills, tyre treads, modern clothes on far people: on 2 Jan 2027 nine such faults had passed the
full-size review of the Puri film because everybody looked at the faces.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageStat

LF = Path(__file__).resolve().parent
W, PER = 960, 8


def outdoor(im: Image.Image) -> bool:
    """Bright enough in the upper part to hold sky or a sunlit street."""
    up = im.convert("L").crop((0, 0, im.width, int(im.height * 0.4))).resize((96, 40))
    return sum(up.histogram()[150:]) / (96 * 40) > 0.15 or ImageStat.Stat(up).mean[0] > 110


def main() -> None:
    name, src, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    ep = json.loads((LF / "episodes" / f"{name}.json").read_text())
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for i in [x["id"] for s in ep["scenes"] for x in s["shots"] if not x.get("reuse")]:
        im = Image.open(src / f"{i}.jpg").convert("RGB")
        if not outdoor(im):
            continue
        h = im.height
        for side in (0, 1):  # two halves, overlapping, so far poles are big enough to see
            x0 = int(im.width * (0.45 if side else 0))
            t = im.crop((x0, int(h * 0.05), x0 + int(im.width * 0.55), int(h * 0.68)))
            t = t.resize((W, int(W * t.height / t.width)))
            ImageDraw.Draw(t).text((8, 6), i + "LR"[side], fill=(255, 0, 0))
            tiles.append(t)
    for k in range(0, len(tiles), PER):
        part = tiles[k:k + PER]
        th = max(t.height for t in part)
        sheet = Image.new("RGB", (2 * W, th * ((len(part) + 1) // 2)))
        for j, t in enumerate(part):
            sheet.paste(t, (j % 2 * W, j // 2 * th))
        sheet.save(out / f"bg{k // PER:02d}.jpg", quality=90)
    print(f"{len(tiles) // 2} outdoor pictures on {-(-len(tiles) // PER)} sheets: look at every one")


if __name__ == "__main__":
    main()
