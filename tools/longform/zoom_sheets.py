"""Enlarged review tiles, so that hands and feet can really be counted (owner, 31 Dec 2026: six toes had passed).

    python tools/longform/zoom_sheets.py EPISODE PICTURE_DIR OUT_DIR [ID ...]
    python tools/longform/zoom_sheets.py EPISODE PICTURE_DIR OUT_DIR --crops < boxes.txt

First form: ONE picture per file at its own size (2 per file for pictures without people). Never review more than one
picture with people per view: at four per sheet a toe is five pixels wide, and that is how the fault got through.
Second form: one line per hand or foot, "ID x0 y0 x1 y1" in a 1000-wide picture; writes 12 enlarged crops per file.
A retouched copy (retouched/EPISODE/ID.jpg) is used where there is one, as in the build.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

LF = Path(__file__).resolve().parent


def picture(ep: str, src: Path, pid: str) -> Image.Image:
    own = LF / "retouched" / ep / f"{pid}.jpg"
    return Image.open(own if own.exists() else src / f"{pid}.jpg").convert("RGB")


def label(im: Image.Image, text: str) -> Image.Image:
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 9 * len(text) + 10, 16), fill="black")
    d.text((4, 3), text, fill="yellow")
    return im


def crop(im: Image.Image, box: list[float], size: tuple[int, int] = (496, 440)) -> Image.Image:
    k = im.width / 1000
    x0, y0, x1, y1 = (int(v * k) for v in box)
    c = im.crop((max(0, x0), max(0, y0), min(im.width, x1), min(im.height, y1)))
    s = min(size[0] / c.width, size[1] / c.height)
    return c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.LANCZOS)


def grid(tiles: list[Image.Image], cols: int, cell: tuple[int, int]) -> Image.Image:
    rows = -(-len(tiles) // cols)
    out = Image.new("RGB", (cols * cell[0], rows * cell[1]))
    for n, t in enumerate(tiles):
        out.paste(t, (n % cols * cell[0], n // cols * cell[1]))
    return out


def main() -> None:
    ep, src, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    if sys.argv[4:5] == ["--crops"]:
        rows = [ln.split() for ln in sys.stdin if ln.strip()]
        tiles = [label(crop(picture(ep, src, i), [float(v) for v in b]), i) for i, *b in rows]
        for n in range(0, len(tiles), 12):
            f = out / f"crops_{n // 12:02d}.jpg"
            grid(tiles[n:n + 12], 4, (500, 444)).save(f, quality=90)
            print(f)
        return
    sys.path.insert(0, str(LF))
    from preflight import people_ids, picture_ids
    spec = json.loads((LF / "episodes" / f"{ep}.json").read_text())
    ids = [i for i in picture_ids(spec) if not sys.argv[4:] or i in sys.argv[4:]]
    people, rest = [i for i in ids if i in people_ids(spec)], [i for i in ids if i not in people_ids(spec)]
    for i in people:
        label(picture(ep, src, i), i).save(out / f"p_{i}.jpg", quality=92)
        print(out / f"p_{i}.jpg")
    for n in range(0, len(rest), 2):
        two = []
        for i in rest[n:n + 2]:
            im = picture(ep, src, i)
            im.thumbnail((1200, 800))
            two.append(label(im, i))
        f = out / f"s_{'_'.join(rest[n:n + 2])}.jpg"
        grid(two, 1, (1200, 800)).save(f, quality=90)
        print(f)


if __name__ == "__main__":
    main()
