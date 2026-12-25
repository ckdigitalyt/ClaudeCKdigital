"""Ice-field thumbnails (calm family, clay saucers). usage: ice_field.py PICTURE_DIR OUT_DIR"""
import sys
from pathlib import Path

import cv2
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


def make(name, pic, scale, shift, erase, lines, strip):
    a = cv2.imread(str(D / f"{pic}.jpg"))
    H, W = a.shape[:2]
    k = W / 960
    for x, y, rx, ry in erase:
        m = np.zeros((H, W), np.uint8)
        cv2.ellipse(m, (int(x * k), int(y * k)), (int(rx * k), int(ry * k)), 0, 0, 360, 255, -1)
        a = cv2.inpaint(a, m, 5, cv2.INPAINT_NS)
        soft = cv2.GaussianBlur(a, (0, 0), 9 * k)  # no streak left where the flame was
        g = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.5 * k)[..., None]
        a = (a * (1 - g) + soft * g).astype(np.uint8)
    w, h = int(1280 * scale), int(round(1280 * scale * H / W))
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    x0 = int((w - 1280) * shift)
    a = a[:, x0:x0 + 1280]
    # more night sky above for the words: the picture's own sky, mirrored and softened
    up = 720 - min(h, 720) if h < 720 else 0
    a = np.vstack([cv2.GaussianBlur(a[:up][::-1], (0, 0), 6), a])[:720] if up else a[h - 720:]
    o = a[..., ::-1].astype(np.float32)
    yy = np.mgrid[0:720, 0:1280][0].astype(np.float32)
    o = 112 + (o - 112) * 1.10 + 10
    o = o * [1.05, 1.0, .95]
    o *= (1 - .35 * np.clip((230 - yy) / 230, 0, 1))[..., None]
    o = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.4, 50, 2)).convert("RGBA")
    lay, sh = Image.new("RGBA", o.size), Image.new("RGBA", o.size)
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, x, y, w, h, c in lines:
        f, b = fit(t, w, h)
        p = (x - b[0] + (w - b[2] + b[0]) / 2, y - b[1])
        ds.text((p[0] + 6, p[1] + 8), t, font=f, fill=(0, 0, 0, 220), stroke_width=13, stroke_fill=(0, 0, 0, 220))
        d.text(p, t, font=f, fill=c, stroke_width=11, stroke_fill=(0, 0, 0))
    t, x, y, w, h = strip
    d.rounded_rectangle((x, y, x + w, y + h), 10, fill=(206, 20, 28))
    f, b = fit(t, w - 36, h - 30)
    d.text((x + (w - b[2] + b[0]) / 2 - b[0], y + (h - b[3] + b[1]) / 2 - b[1]), t, font=f, fill=WH)
    o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    o.alpha_composite(lay)
    o.convert("RGB").save(O / f"{name}.jpg", quality=95)


make("field_family", "t30", 1.0, 0, [(475, 495, 21, 24)], [("মাঠে জমতো বরফ!", 170, 14, 940, 122, Y)], ("২০০ বছর আগে", 26, 612, 330, 90))
make("field_grandpa", "t29", 1.0, 0, [], [("মাঠে বরফ!", 560, 16, 690, 150, Y)], ("২০০ বছর আগে", 26, 612, 330, 90))
