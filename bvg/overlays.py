"""Bengali text graphics (subtitles, title/chapter cards, thumbnail parts) with Pillow + raqm.

Bengali needs complex text shaping (conjuncts, vowel signs); Pillow's RAQM layout
engine (HarfBuzz + FriBiDi) does it correctly. We refuse to run without it rather
than silently render broken text.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

from .config import FONTS

if not features.check("raqm"):  # pragma: no cover - environment guard
    raise RuntimeError("Pillow was built without libraqm; Bengali text would render incorrectly. "
                       "Install libraqm (apt-get install libraqm0) and reinstall Pillow.")

SUB_FONT = FONTS / "HindSiliguri-Bold.ttf"
DISPLAY_FONT = FONTS / "BalooDa2.ttf"
SERIF_FONT = FONTS / "NotoSerifBengali.ttf"

PARCHMENT = (246, 228, 182)
PARCHMENT_DARK = (214, 182, 120)
INK = (28, 18, 10)
RED = (200, 16, 24)


@lru_cache(maxsize=64)
def font(path: str, size: int, variation: str | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)
    if variation:
        try:
            f.set_variation_by_name(variation)
        except Exception:  # noqa: BLE001 - static font
            pass
    return f


def display_font(size: int, weight: str = "ExtraBold"):
    return font(str(DISPLAY_FONT), size, weight)


def text_size(text: str, f, stroke: int = 0) -> tuple[int, int, int, int]:
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    b = d.multiline_textbbox((0, 0), text, font=f, stroke_width=stroke, language="bn", spacing=8, align="center")
    return tuple(int(round(v)) for v in b)


def fit_font(text: str, max_w: int, max_size: int, min_size: int = 20, maker=display_font, stroke_ratio=0.0):
    size = max_size
    while size > min_size:
        f = maker(size)
        b = text_size(text, f, int(size * stroke_ratio))
        if b[2] - b[0] <= max_w:
            return f
        size -= 2
    return maker(min_size)


# ---------------------------------------------------------------------------
def subtitle_image(text: str, width: int, size: int = 56) -> Image.Image:
    """White Bengali subtitle with a thick dark outline and soft shadow (RGBA, tight box)."""
    f = font(str(SUB_FONT), size)
    stroke = max(3, size // 14)
    b = text_size(text, f, stroke)
    w, h = b[2] - b[0] + 40, b[3] - b[1] + 40
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).multiline_text((20 - b[0] + 3, 20 - b[1] + 4), text, font=f, fill=(0, 0, 0, 170),
                                          stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 170),
                                          language="bn", spacing=8, align="center")
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(img).multiline_text((20 - b[0], 20 - b[1]), text, font=f, fill=(255, 255, 255, 255),
                                       stroke_width=stroke, stroke_fill=(10, 10, 10, 255),
                                       language="bn", spacing=8, align="center")
    if img.width > width:
        img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    return img


def parchment(w: int, h: int, seed: int = 0, torn: bool = True) -> Image.Image:
    """Aged paper banner with torn edges, like the reference thumbnails."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.array(PARCHMENT, np.float32)
    dark = np.array(PARCHMENT_DARK, np.float32)
    # radial darkening toward the edges + blotchy noise
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    small = rng.random((max(2, h // 24), max(2, w // 24))).astype(np.float32)
    blot = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC),
                      np.float32) / 255.0
    mix = np.clip(0.55 * r ** 2.2 + 0.25 * blot, 0, 1)[..., None]
    rgb = base * (1 - mix) + dark * mix
    rgb += rng.normal(0, 4, rgb.shape)
    alpha = np.full((h, w), 255, np.uint8)
    if torn:
        m = max(4, min(w, h) // 25)
        for side in range(4):
            n = w if side < 2 else h
            prof = np.convolve(rng.random(n + 20), np.ones(9) / 9, mode="same")[10:n + 10]
            depth = (prof * m * 1.8).astype(int)
            for i in range(n):
                d = depth[i]
                if side == 0:
                    alpha[:d, i] = 0
                elif side == 1:
                    alpha[h - d:, i] = 0
                elif side == 2:
                    alpha[i, :d] = 0
                else:
                    alpha[i, w - d:] = 0
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    img.putalpha(Image.fromarray(alpha))
    return img


def ribbon(w: int, h: int, color=RED) -> Image.Image:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    notch = h // 3
    d.polygon([(0, 0), (w, 0), (w - notch, h // 2), (w, h), (0, h), (notch, h // 2)], fill=color + (255,))
    d.line([(notch + 4, 6), (w - notch - 4, 6)], fill=(255, 255, 255, 60), width=2)
    return img


def drop_shadow(img: Image.Image, offset=(8, 10), blur=10, opacity=150) -> Image.Image:
    pad = blur * 3
    w, h = img.size
    out = Image.new("RGBA", (w + pad * 2 + abs(offset[0]), h + pad * 2 + abs(offset[1])), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, opacity))
    sh.putalpha(img.getchannel("A").point(lambda a: a * opacity // 255))
    out.alpha_composite(sh, (pad + offset[0], pad + offset[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(img, (pad, pad))
    return out


def draw_highlighted(draw: ImageDraw.ImageDraw, xy, text: str, f, highlight: str | None,
                     fill=INK, hi_fill=RED, stroke=0, stroke_fill=(255, 255, 255)):
    """Draw one line, colouring the `highlight` word red (word-level, shaping kept per word)."""
    x, y = xy
    space = draw.textlength(" ", font=f, language="bn")
    for wi, word in enumerate(text.split()):
        col = hi_fill if highlight and highlight.strip("!?।,") and highlight.strip("!?।,") in word else fill
        draw.text((x, y), word, font=f, fill=col, stroke_width=stroke, stroke_fill=stroke_fill, language="bn")
        x += draw.textlength(word, font=f, language="bn") + space


def line_width(text: str, f) -> float:
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    space = d.textlength(" ", font=f, language="bn")
    ws = text.split()
    return sum(d.textlength(w, font=f, language="bn") for w in ws) + space * (len(ws) - 1)


def title_card(title: str, subtitle: str | None, width: int, seed: int = 0) -> Image.Image:
    """Parchment banner with the video title (used in the first seconds of the video)."""
    max_w = int(width * 0.62)
    f = fit_font(title, max_w, 92, 40)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    tb = d0.textbbox((0, 0), title, font=f, language="bn")
    tw = int(tb[2] - tb[0])
    th = f.size + 30
    sub_f = font(str(SUB_FONT), 44)
    sw = int(line_width(subtitle, sub_f)) if subtitle else 0
    w = max(tw, sw) + 140
    h = th + (sub_f.size + 40 if subtitle else 0) + 70
    card = parchment(w, h, seed)
    d = ImageDraw.Draw(card)
    d.text(((w - tw) // 2 - tb[0], 30), title, font=f, fill=INK, language="bn")
    if subtitle:
        rb = ribbon(sw + 90, sub_f.size + 34)
        ImageDraw.Draw(rb).text((45, 8), subtitle, font=sub_f, fill=(255, 255, 255), language="bn")
        card.alpha_composite(rb, ((w - rb.width) // 2, th + 40))
    return drop_shadow(card)


def chapter_card(number_text: str, title: str, seed: int = 0) -> Image.Image:
    f_num = font(str(SUB_FONT), 38)
    f_title = display_font(64)
    tw = int(max(line_width(title, f_title), line_width(number_text, f_num)))
    w, h = tw + 110, f_num.size + f_title.size + 80
    card = parchment(w, h, seed)
    d = ImageDraw.Draw(card)
    d.text((55, 22), number_text, font=f_num, fill=RED, language="bn")
    d.text((55, 22 + f_num.size + 12), title, font=f_title, fill=INK, language="bn")
    return drop_shadow(card)


def vignette(width: int, height: int, strength: float = 0.38) -> np.ndarray:
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    r = np.sqrt(((x - width / 2) / (width / 2)) ** 2 + ((y - height / 2) / (height / 2)) ** 2) / np.sqrt(2)
    v = 1 - strength * np.clip((r - 0.45) / 0.55, 0, 1) ** 1.6
    return (np.repeat(v[..., None], 3, axis=2) * 255).astype(np.uint8)
