"""Ice thumbnail in the layout of the 246k-view video, own picture and words. usage: ice_formula.py PICTURE_DIR OUT_DIR"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from thumbnail import font  # noqa: E402

D, O = Path(sys.argv[1]), Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)


def make(name, pic, crop, lines):
    a = Image.open(D / f"{pic}.jpg").convert("RGB")
    W, H = a.size
    x, y, w = crop
    a = a.crop((int(x * W), int(y * H), int((x + w) * W), min(H, int(y * H + w * W * 9 / 16)))).resize((1280, 720), Image.LANCZOS)
    o = np.asarray(a).astype(np.float32)
    yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
    o = 105 + (o - 105) * 1.08 + 12
    warm = np.exp(-(((xx - 330) / 330) ** 2 + ((yy - 330) / 330) ** 2))[..., None]
    o *= 1 + .22 * warm                       # a little more light on the man
    o = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.4, 45, 2)).convert("RGBA")
    lay, sh = Image.new("RGBA", o.size), Image.new("RGBA", o.size)
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, cx, top, size, c in lines:
        f = font(size)
        b = f.getbbox(t)
        p = (cx - (b[0] + b[2]) / 2, top - b[1])
        ds.text((p[0] + 6, p[1] + 8), t, font=f, fill=(0, 0, 0, 230), stroke_width=14, stroke_fill=(0, 0, 0, 230))
        d.text(p, t, font=f, fill=c, stroke_width=11, stroke_fill=(0, 0, 0))
    o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    o.alpha_composite(lay)
    o.convert("RGB").save(O / f"{name}.jpg", quality=95)


Y, WH = (255, 214, 0), (255, 255, 255)
make("formula_a", "t33", (.03, .02, .93), [("মাঠে", 985, 26, 135, WH), ("জমতো", 985, 186, 158, Y), ("বরফ!", 985, 338, 158, Y)])
make("formula_b", "t35", (.05, .05, .93), [("মাঠে", 985, 26, 135, WH), ("জমতো", 985, 186, 158, Y), ("বরফ!", 985, 338, 158, Y)])
