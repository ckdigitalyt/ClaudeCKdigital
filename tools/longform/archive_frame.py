"""Frame a real out-of-copyright picture for a documentary episode.

    python tools/longform/archive_frame.py IN.jpg OUT.jpg "Bengali label"

The original is shown whole and unaltered on dark paper with a thin gold rule and a label that says what it is, so a
viewer always knows a real archive picture from a painted one. In the episode a shot shows it with
{"id": "s29", "reuse": "s28", "archive": "tools/longform/archive/<episode>/x.jpg"}; name the source in the
video's description too. Use only pictures whose copyright has expired.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "short"))
W, H = 1536, 1024


def frame(src: Image.Image, label: str) -> Image.Image:
    from make_short import font, text_img
    rng = np.random.default_rng(3)
    y, x = np.mgrid[0:H, 0:W]
    glow = 1 - 0.55 * np.hypot((x - W / 2) / W, (y - H / 2) / H) * 1.6
    base = np.array([52, 38, 28])[None, None] * glow[..., None] + rng.normal(0, 2.2, (H, W, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    src = src.convert("RGB")
    k = min(1130 / src.width, 720 / src.height)
    pic = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS)
    x0, y0 = (W - pic.width) // 2, (H - 90 - pic.height) // 2
    box = (x0 - 22, y0 - 22, x0 + pic.width + 22, y0 + pic.height + 22)
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rectangle((box[0] + 10, box[1] + 14, box[2] + 10, box[3] + 14), fill=170)
    im.paste((0, 0, 0), mask=sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.rectangle(box, fill=(232, 220, 196))
    d.rectangle((x0 - 5, y0 - 5, x0 + pic.width + 4, y0 + pic.height + 4), outline=(160, 122, 62), width=2)
    im.paste(pic, (x0, y0))
    t = text_img(label, font("HindSiliguri-SemiBold.ttf", 40), (240, 214, 150), stroke=2, stroke_fill=(20, 12, 6))
    im.paste(t, ((W - t.width) // 2, box[3] + 22), t)
    return im


if __name__ == "__main__":
    out = Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    frame(Image.open(sys.argv[1]), sys.argv[3]).save(out, quality=93)
