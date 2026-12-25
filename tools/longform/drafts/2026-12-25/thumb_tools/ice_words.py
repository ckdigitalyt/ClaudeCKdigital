"""Ice thumbnails "burnt!": film-photo picture + words. usage: ice_words.py PICTURE_DIR OUT_DIR"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from thumbnail import font  # noqa: E402

D, O = Path(sys.argv[1]), Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)
Y, WH = (255, 214, 0), (255, 255, 255)


def fit(t, w, h):
    s = 260
    while True:
        f = font(s)
        b = f.getbbox(t)
        if b[2] - b[0] <= w and b[3] - b[1] <= h:
            return f, b
        s -= 2


def make(name, pic, crop, lines, strip, dark):
    a = Image.open(D / f"{pic}.jpg").convert("RGB")
    x, y, w = crop  # part of the width, so that the face is large
    W, H = a.size
    a = a.crop((int(x * W), int(y * H), int((x + w) * W), int(y * H + w * W * 9 / 16))).resize((1280, 720), Image.LANCZOS)
    o = np.asarray(a).astype(np.float32)
    yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
    top = np.clip((xx - dark[0] + 420) / 700, 0, 1) ** 1.3 * np.clip((dark[1] + 160 - yy) / 420, 0, 1)   # behind the words, no visible edge
    o = 118 + (o - 118) * 1.12 + 4
    o *= (1 - .62 * top)[..., None]
    o = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 60, 2)).convert("RGBA")
    lay = Image.new("RGBA", o.size)
    sh = Image.new("RGBA", o.size)
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, x, y, w, h, c in lines:
        f, b = fit(t, w, h)
        p = (x - b[0] + (w - b[2] + b[0]) / 2, y - b[1])
        ds.text((p[0] + 7, p[1] + 9), t, font=f, fill=(0, 0, 0, 220), stroke_width=14, stroke_fill=(0, 0, 0, 220))
        d.text(p, t, font=f, fill=c, stroke_width=12, stroke_fill=(0, 0, 0))
    t, x, y, w, h = strip
    d.rounded_rectangle((x, y, x + w, y + h), 10, fill=(206, 20, 28))
    f, b = fit(t, w - 36, h - 30)
    d.text((x + (w - b[2] + b[0]) / 2 - b[0], y + (h - b[3] + b[1]) / 2 - b[1]), t, font=f, fill=WH)
    o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    o.alpha_composite(lay)
    o.convert("RGB").save(O / f"{name}.jpg", quality=95)


make("burnt_fist", "t26", (0, .02, .86), [("পুড়ে", 700, 40, 470, 150, Y), ("গেলো!", 690, 205, 520, 165, Y)],
     ("প্রথমবার বরফ ছুঁয়ে!", 30, 594, 560, 104), (560, 420))
make("burnt_face", "t27", (.04, .0, .92), [("পুড়ে", 760, 50, 450, 150, Y), ("গেলো!", 740, 215, 500, 165, Y)],
     ("প্রথমবার বরফ ছুঁয়ে!", 30, 594, 560, 104), (640, 440))
make("feels_hot", "t28", (.0, .0, 1), [("বরফের", 740, 50, 470, 135, WH), ("গরম লাগবে!", 700, 205, 545, 150, Y)],
     ("কলকাতা, ১৮৩৩", 30, 600, 420, 96), (600, 440))
