"""Pithe bhoot thumbnails: A the mystery (children, footprints, eyes in the dark), B the thief caught. usage: pithe_words.py PICTURE_DIR OUT_DIR"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from thumbnail import font  # noqa: E402

D, O = Path(sys.argv[1]), Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)
Y, WH = (255, 214, 0), (255, 255, 255)


def words(a, name, lines, size=None):
    a = ImageEnhance.Color(ImageEnhance.Brightness(a).enhance(1.12)).enhance(1.08).convert("RGBA")
    lay, sh = Image.new("RGBA", a.size), Image.new("RGBA", a.size)
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, x0, top, width, c in lines:
        s = size or 260
        while not size and font(s).getbbox(t)[2] - font(s).getbbox(t)[0] > width:
            s -= 2
        f = font(s)
        b = f.getbbox(t)
        p = (x0 - b[0], top if size else top - b[1])
        ds.text((p[0] + 6, p[1] + 8), t, font=f, fill=(0, 0, 0, 230), stroke_width=14, stroke_fill=(0, 0, 0, 230))
        d.text(p, t, font=f, fill=c, stroke_width=11, stroke_fill=(0, 0, 0))
    a.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    a.alpha_composite(lay)
    a.convert("RGB").save(O / f"{name}.jpg", quality=95)


a = Image.open(D / "t5.jpg").convert("RGB").resize((1280, 717)).crop((0, 0, 1280, 717)).resize((1280, 720))
n = np.asarray(a).astype(np.float32)
edge = 378                                                 # the picture's own flat blue strip ends here
col = np.asarray(Image.fromarray(n[:, edge + 4:edge + 24].astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32).mean(1, keepdims=True)
fade = np.linspace(.35, 1, edge)[None, :, None]
n[:, :edge] = col * fade
a = Image.fromarray(np.clip(n, 0, 255).astype(np.uint8)).convert("RGBA")
g = Image.new("RGBA", a.size)
dg = ImageDraw.Draw(g)
for x in (205, 300):                                       # two eyes watching from the dark
    dg.ellipse((x - 48, 512, x + 48, 608), fill=(255, 220, 40, 150))
a.alpha_composite(g.filter(ImageFilter.GaussianBlur(20)))
d = ImageDraw.Draw(a)
for x in (205, 300):
    d.ellipse((x - 36, 524, x + 36, 596), fill=(255, 226, 40), outline=(20, 14, 40), width=5)
    d.ellipse((x + 2, 542, x + 28, 578), fill=(15, 10, 25))
    d.ellipse((x + 16, 547, x + 24, 555), fill=(255, 255, 255))
words(a, "mystery", [("কে খেলো", 30, 40, 470, WH), ("পিঠে?", 30, 200, 440, Y)])
b = Image.open(D / "t6.jpg").convert("RGB")
W, H = b.size
b = b.crop((int(.04 * W), int(.06 * H), int(.96 * W), int(.06 * H) + int(.92 * W * 9 / 16))).resize((1280, 720), Image.LANCZOS)
words(b, "caught", [("দশটা পিঠে", 24, 24, 500, WH), ("উধাও!", 330, 560, 330, Y)])
if (D / "join.jpg").exists():
    c = Image.open(D / "join.jpg").convert("RGB").resize((1280, 717), Image.LANCZOS).resize((1280, 720))
    words(c, "greedy", [("পেটুক", 545, -14, 0, WH), ("ভূত!", 912, -14, 0, Y)], size=132)   # one size: both words hang from one line
