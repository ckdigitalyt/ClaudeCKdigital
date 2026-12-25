"""1280x720 YouTube thumbnails built to be clicked in a phone feed.

    python tools/longform/thumbnail.py SPEC.json OUTDIR      -> OUTDIR/thumb_a.jpg, thumb_b.jpg, ...
    python tools/longform/thumbnail.py SPEC.json OUT.jpg     -> first variant only

SPEC: {"badge": "১৯৩০", "variants": [
         {"art": "tools/longform/x/t1.jpg", "focus": [0.6, 0.4], "text_side": "left",
          "lines": [["পাতা সরালেই…", "yellow"]], "mark": "?", "mark_at": [0.17, 0.42]}, ...]}
An old single-thumbnail spec ({"hero": ..., "lines": ...}) still works and becomes one variant.

Rules this encodes (what consistently raises click-through in feeds):
- One full-bleed painting made for the thumbnail (one dominant emotional subject, empty dark side for text),
  graded for contrast and saturation, with a vignette so the subject pops at 160-250 px wide.
- At most 2 short lines, as large as fits; thick black outline and drop shadow; text sits in the empty
  side, never in the bottom-right corner where YouTube prints the duration.
- Text adds to the title instead of repeating it; an optional big "?" mark over the mystery element.
- Each variant is checked for legibility at phone size (text at least 15 px tall when shown 246 px wide).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "assets/fonts"
W, H = 1280, 720
COL = {"yellow": (255, 214, 0), "white": (255, 255, 255), "red": (255, 52, 52), "orange": (255, 150, 20)}
FEED_W = 246  # a thumbnail's width in the mobile home feed, roughly
MIN_FEED_PX = 15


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


def grade(img, soft=False):
    if soft:  # a photographic picture keeps its own light: the full grade below made it harsh (owner, 25 Dec 2026)
        return ImageEnhance.Color(ImageEnhance.Contrast(img).enhance(1.04)).enhance(1.06)
    # lift the shadows first: our night paintings came out far darker (mean luma ~53) than the thumbnails that win
    # Bengali story feeds (70-130), and a dark thumbnail disappears in a dark-mode feed
    lut = [int(255 * (i / 255) ** 0.78) for i in range(256)]
    img = img.point(lut * 3)
    img = ImageEnhance.Contrast(img).enhance(1.18)
    img = ImageEnhance.Color(img).enhance(1.22)
    img = img.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    # vignette: darken the edges so the subject and the text stand out
    v = Image.new("L", (W // 8, H // 8), 0)
    ImageDraw.Draw(v).ellipse((-W // 40, -H // 30, W // 8 + W // 40, H // 8 + H // 30), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    return Image.composite(img, ImageEnhance.Brightness(img).enhance(0.62), v)


def fit(text, max_w, max_h, size=230):
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 50:
        f = font(size)
        b = probe.textbbox((0, 0), text, font=f, stroke_width=max(8, size // 14), language="bn")
        if b[2] - b[0] <= max_w and b[3] - b[1] <= max_h:
            return f, b
        size -= 6
    return f, b


def shadowed_text(canvas, xy, text, f, fill, stroke):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 8, xy[1] + 10), text, font=f, fill=(0, 0, 0, 200), stroke_width=stroke,
                            stroke_fill=(0, 0, 0, 200), language="bn")
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(canvas).text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0),
                                language="bn")


def draw_strip(canvas, strip):
    sw = int(W * 0.80)  # stops short of the bottom-right corner where YouTube prints the duration
    f, b = fit(strip, sw - 70, 92, 96)
    sx, sy, sh_ = 30, H - 40 - 118, 118
    d = ImageDraw.Draw(canvas)
    tw = b[2] - b[0]
    d.rounded_rectangle((sx, sy, sx + tw + 64, sy + sh_), radius=18, fill=(200, 18, 28))
    d.text((sx + 32 - b[0], sy + (sh_ - (b[3] - b[1])) // 2 - b[1]), strip, font=f, fill=(255, 255, 255),
           stroke_width=0, language="bn")


def render(v, badge, out):
    art = Image.open(ROOT / v["art"]).convert("RGB")
    canvas = grade(cover(art, W, H, *v.get("focus", [0.5, 0.4])), v.get("grade") == "soft").convert("RGBA")
    side = v.get("text_side", "left")
    if v.get("blocks"):  # words placed one by one around a full bright scene, as the 100-years-ago hits do (24 Dec 2026)
        smallest = 10**9
        for t in v["blocks"]:  # {"t": text, "at": [x, y], "w": width, "h": height, "c": colour, "bg": "red" for a label}
            f, b = fit(t["t"], t["w"], t.get("h", 200), 260)
            x, y = t["at"]
            if t.get("bg"):
                b = ImageDraw.Draw(canvas).textbbox((0, 0), t["t"], font=f, language="bn")
                d = ImageDraw.Draw(canvas)
                d.rounded_rectangle((x, y, x + b[2] - b[0] + 52, y + b[3] - b[1] + 40), radius=18, fill=(200, 18, 28))
                d.text((x + 26 - b[0], y + 20 - b[1]), t["t"], font=f, fill=COL[t.get("c", "white")], language="bn")
            else:
                shadowed_text(canvas, (x - b[0], y - b[1]), t["t"], f, COL[t.get("c", "yellow")], max(9, f.size // 12))
            smallest = min(smallest, b[3] - b[1])
        canvas.convert("RGB").save(out, quality=93)
        if smallest * FEED_W / W < MIN_FEED_PX:
            print(f"WARNING {Path(out).name}: text only {smallest * FEED_W / W:.0f}px tall in the phone feed; use fewer words")
        return smallest * FEED_W / W
    lines = v["lines"][:2]
    if side == "top":  # cartoon feeds: one short title across the top of a full scene (packaging research, 24 Dec)
        bw, bh = int(W * v.get("text_w", 0.92)), int(H * 0.26)
        f, b = fit(lines[0][0], bw, bh, 260)
        x, y = (W - (b[2] - b[0])) // 2 - b[0], 34 - b[1]
        glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).text((x, y), lines[0][0], font=f, fill=(0, 0, 0, 230), language="bn",
                                  stroke_width=f.size // 6, stroke_fill=(0, 0, 0, 230))
        canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
        shadowed_text(canvas, (x, y), lines[0][0], f, COL.get(lines[0][1], lines[0][1]), max(10, f.size // 11))
        if v.get("strip"):
            draw_strip(canvas, v["strip"])
        canvas.convert("RGB").save(out, quality=93)
        feed_px = (b[3] - b[1]) * FEED_W / W
        if feed_px < MIN_FEED_PX:
            print(f"WARNING {Path(out).name}: text only {feed_px:.0f}px tall in the phone feed; use fewer words")
        return feed_px
    box_w = int(W * v.get("text_w", 0.46))
    x0 = 44 if side == "left" else W - box_w - 44
    top = 150 if badge else 70
    strip = v.get("strip")  # a red banner along the bottom-left with one short fact, as Bengali history hits use
    bottom = H - 60 - (150 if strip else 0)
    max_h = (bottom - top) // max(1, len(lines)) - 20
    size = min(fit(t, box_w, max_h)[0].size for t, _ in lines)  # one size for every line
    fonts = [fit(t, box_w, max_h, size) for t, _ in lines]
    total = sum(b[3] - b[1] for _, b in fonts) + 24 * (len(lines) - 1)
    y = top + max(0, (bottom - 30 - top - total) // 3)  # upper part of the free area, clear of the duration stamp
    if "text_top" in v:  # words high on an empty wall, so they never cover the pot or the food
        y = v["text_top"]
    smallest = 10**9
    for (text, col), (f, b) in zip(lines, fonts):
        x = x0 - b[0] if side == "left" else x0 + box_w - (b[2] - b[0]) - b[0]
        shadowed_text(canvas, (x, y - b[1]), text, f, COL.get(col, col), max(8, f.size // 14))
        smallest = min(smallest, b[3] - b[1])
        y += (b[3] - b[1]) + 24
        end = (x + b[2], y - 24 - (b[3] - b[1]), b[3] - b[1])
    if v.get("pill"):  # one short fact in red, on the same row as the last line
        f = fit(v["pill"], v.get("pill_w", 400), 200, 72)[0]
        d = ImageDraw.Draw(canvas)
        b = d.textbbox((0, 0), v["pill"], font=f, language="bn")
        px, ph = end[0] + 26, b[3] - b[1] + 40
        py = end[1] + (end[2] - ph) // 2
        d.rounded_rectangle((px, py, px + b[2] - b[0] + 44, py + ph), radius=16, fill=(200, 18, 28))
        d.text((px + 22 - b[0], py + 20 - b[1]), v["pill"], font=f, fill=(255, 255, 255), language="bn")
    if v.get("mark"):
        mx, my = v.get("mark_at", [0.18, 0.45])
        f = font(330)
        b = ImageDraw.Draw(canvas).textbbox((0, 0), v["mark"], font=f, language="bn")
        pos = (int(mx * W - (b[0] + b[2]) / 2), int(my * H - (b[1] + b[3]) / 2))
        glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).text(pos, v["mark"], font=f, fill=(255, 170, 0, 255), language="bn")
        canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
        shadowed_text(canvas, pos, v["mark"], f, COL["yellow"], 12)
    if strip:
        draw_strip(canvas, strip)
    if badge:
        f = font(54)
        d = ImageDraw.Draw(canvas)
        b = d.textbbox((0, 0), badge, font=f, language="bn")
        bw, bh = b[2] - b[0] + 44, b[3] - b[1] + 26
        bx = 34 if side == "left" else W - bw - 34
        d.rounded_rectangle((bx, 36, bx + bw, 36 + bh), radius=14, fill=(205, 22, 30))
        d.text((bx + 22 - b[0], 36 + 13 - b[1]), badge, font=f, fill=(255, 255, 255), language="bn")
    canvas.convert("RGB").save(out, quality=93)
    feed_px = smallest * FEED_W / W
    if feed_px < MIN_FEED_PX:
        print(f"WARNING {Path(out).name}: text only {feed_px:.0f}px tall in the phone feed; use fewer words")
    return feed_px


def main(spec_path, out):
    sp = json.loads(Path(spec_path).read_text())
    if "variants" not in sp:  # old single-thumbnail spec
        sp = {"badge": sp.get("badge"), "variants": [{"art": sp["hero"], "focus": sp.get("hero_focus", [0.5, 0.35]),
                                                      "lines": sp["lines"]}]}
    out = Path(out)
    if out.suffix == ".jpg":  # one file asked for: the first variant
        render(sp["variants"][0], sp["variants"][0].get("badge", sp.get("badge")), out)
        return
    out.mkdir(parents=True, exist_ok=True)
    for i, v in enumerate(sp["variants"][:3]):
        f = out / f"thumb_{'abc'[i]}.jpg"
        px = render(v, v.get("badge", sp.get("badge")), f)
        print(f"{f}  text {px:.0f}px tall in the phone feed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
