"""1280x720 YouTube thumbnail: one emotional face large on the right, 2-3 huge words on the left, a badge.

    python tools/longform/thumbnail.py SPEC.json OUT.jpg
SPEC: {"hero": img, "hero_focus": [x, y], "bg": img (optional, else hero blurred), "badge": "১০০ বছর আগে",
       "lines": [["প্রথম দেখা", "yellow"], ["বিয়ের রাতে!", "white"]]}
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "assets/fonts"
W, H = 1280, 720
COL = {"yellow": (255, 214, 64), "white": (255, 255, 255), "red": (230, 40, 40)}


def font(size):
    f = ImageFont.truetype(str(FONTS / "BalooDa2.ttf"), size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name("ExtraBold")
    except Exception:  # noqa: BLE001
        pass
    return f


def cover(img, w, h, fx=0.5, fy=0.5):
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s + 1), int(img.height * s + 1)), Image.LANCZOS)
    x = int(min(max(fx * img.width - w / 2, 0), img.width - w))
    y = int(min(max(fy * img.height - h / 2, 0), img.height - h))
    return img.crop((x, y, x + w, y + h))


def fit_text(text, max_w, size):
    while size > 40:
        f = font(size)
        b = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), text, font=f, stroke_width=10, language="bn")
        if b[2] - b[0] <= max_w:
            return f, b
        size -= 6
    return f, b


def main(spec_path, out):
    sp = json.loads(Path(spec_path).read_text())
    hero = Image.open(ROOT / sp["hero"]).convert("RGB")
    hero = hero.crop((0, 0, hero.width, int(hero.height * 0.955)))
    bg = Image.open(ROOT / sp["bg"]).convert("RGB") if sp.get("bg") else hero
    canvas = cover(bg, W, H).filter(ImageFilter.GaussianBlur(3))
    canvas = ImageEnhance.Brightness(canvas).enhance(0.55)
    hw = int(W * 0.56)  # hero panel on the right, soft left edge
    hp = ImageEnhance.Contrast(cover(hero, hw, H, *sp.get("hero_focus", [0.5, 0.35]))).enhance(1.12)
    hp = ImageEnhance.Color(hp).enhance(1.15)
    ramp = [min(255, int(255 * (x / (hw * 0.38)) ** 1.3)) for x in range(hw)]  # soft left edge
    mask = Image.new("L", (hw, 1))
    mask.putdata(ramp)
    mask = mask.resize((hw, H))
    canvas.paste(hp, (W - hw, 0), mask)
    d = ImageDraw.Draw(canvas)
    y = 150
    for text, col in sp["lines"]:
        f, b = fit_text(text, int(W * 0.58), 150)
        d.text((40 - b[0], y - b[1]), text, font=f, fill=COL.get(col, col), stroke_width=10, stroke_fill=(0, 0, 0),
               language="bn")
        y += (b[3] - b[1]) + 26
    if sp.get("badge"):
        f = font(56)
        b = d.textbbox((0, 0), sp["badge"], font=f, language="bn")
        bw, bh = b[2] - b[0] + 44, b[3] - b[1] + 26
        d.rounded_rectangle((34, 40, 34 + bw, 40 + bh), radius=14, fill=(200, 24, 30))
        d.text((56 - b[0], 40 + 13 - b[1]), sp["badge"], font=f, fill=(255, 255, 255), language="bn")
    canvas.save(out, quality=92)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
