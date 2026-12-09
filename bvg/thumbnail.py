"""Click-worthy thumbnail in the reference style: torn-parchment headline with a red
highlight word, red ribbon tagline and a corner scroll, over a dramatic illustration."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

from . import overlays as ov
from .images import build_prompt, cover, generate_one

TW, TH = 1280, 720


def make_background(script, cfg, workdir: Path) -> Path:
    out = workdir / "thumb_bg.jpg"
    prompt = build_prompt({"image_prompt_en": script.get("thumbnail_prompt_en") or
                           script["scenes"][0]["image_prompt_en"]}, script, cfg)
    prompt += ", close-up worried faces in the foreground, extremely dramatic, bright saturated colours"

    import cv2
    import numpy as np

    faces_model = None
    if hasattr(cv2, "CascadeClassifier"):  # OpenCV 4.x only; 5.x removed Haar cascades
        faces_model = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    def score(st, path):
        """Vivid + contrasty + sharp, strongly rewarding big clear faces (they drive clicks)."""
        base = st["sat"] * st["std"] * min(st["mean"], 140) * min(st["sharpness"], 400) ** 0.3
        if faces_model is None:
            return base
        g = cv2.cvtColor(np.asarray(Image.open(path).convert("RGB").resize((640, 360))), cv2.COLOR_RGB2GRAY)
        faces = faces_model.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
        area = sum(w * h for _, _, w, h in faces) / (640 * 360)
        return base * (1 + min(area, 0.25) * 6)

    candidates = []
    for k in range(3):  # best of three
        cand = workdir / f"thumb_bg_{k}.jpg"
        res = generate_one(prompt, cand, cfg, base_seed=4242 + 977 * k, avoid_hashes=[])
        if res["provider"] != "placeholder":
            candidates.append((score(res["stats"], cand), cand))
    if not candidates:  # scene images only as a fallback: they are not composed as thumbnails
        for s in script["scenes"]:
            if s.get("image") and s["image"]["provider"] != "placeholder" and not s["image"].get("vision_problems"):
                candidates.append((score(s["image"]["stats"], s["image"]["path"]), Path(s["image"]["path"])))
    if not candidates:
        candidates = [(0, Path(script["scenes"][0]["image"]["path"]))]
    best = max(candidates, key=lambda c: c[0])[1]
    Image.open(best).save(out, quality=95)
    return out


def compose(script, bg_path: Path, out: Path) -> Path:
    th = script.get("thumbnail", {})
    line1, line2 = th.get("line1", ""), th.get("line2", "")
    hi = th.get("highlight")
    bg = cover(Image.open(bg_path).convert("RGB"), TW, TH, y_bias=0.5)
    bg = ImageEnhance.Color(bg).enhance(1.3)
    bg = ImageEnhance.Contrast(bg).enhance(1.12).convert("RGBA")

    # headline banner
    max_text_w = int(TW * 0.66)
    longest = line1 if len(line1) >= len(line2) else line2
    size = 118
    while size > 50 and ov.line_width(longest, ov.display_font(size)) > max_text_w:
        size -= 4
    f = ov.display_font(size)
    w1, w2 = ov.line_width(line1, f), ov.line_width(line2, f)
    bw = int(max(w1, w2)) + 110
    line_h = int(size * 1.08)
    bh = line_h * 2 + 70
    banner = ov.parchment(bw, bh, seed=7)
    d = ImageDraw.Draw(banner)
    y = 22
    for line, lw in ((line1, w1), (line2, w2)):
        ov.draw_highlighted(d, ((bw - lw) / 2, y), line, f, hi)
        y += line_h
    banner = banner.rotate(-1.2, expand=True, resample=Image.BICUBIC)
    banner = ov.drop_shadow(banner, blur=8)
    bx = (TW - banner.width) // 2
    bg.alpha_composite(banner, (bx, -18))
    top_after = banner.height - 50

    # ribbon tagline
    tag = th.get("ribbon")
    if tag:
        rf = ov.display_font(56)
        while ov.line_width(tag, rf) > TW * 0.6 and rf.size > 30:
            rf = ov.display_font(rf.size - 4)
        tw = int(ov.line_width(tag, rf))
        rb = ov.ribbon(tw + 110, rf.size + 40)
        ImageDraw.Draw(rb).text((55, 10), tag, font=rf, fill=(255, 245, 200), language="bn",
                                stroke_width=2, stroke_fill=(90, 0, 0))
        rb = ov.drop_shadow(rb, blur=6)
        bg.alpha_composite(rb, ((TW - rb.width) // 2, top_after))

    # corner scroll
    corner = th.get("corner")
    if corner:
        words = corner.split()
        lines = [" ".join(words[: max(1, len(words) // 2)]), " ".join(words[max(1, len(words) // 2):])]
        lines = [x for x in lines if x]
        cf = ov.display_font(44)
        cw = int(max(ov.line_width(x, cf) for x in lines)) + 70
        ch = int(cf.size * 1.15) * len(lines) + 40
        scroll = ov.parchment(cw, ch, seed=3)
        sd = ImageDraw.Draw(scroll)
        yy = 18
        for k, x in enumerate(lines):
            lw = ov.line_width(x, cf)
            sd.text(((cw - lw) / 2, yy), x, font=cf, fill=ov.RED if k == len(lines) - 1 else ov.INK, language="bn")
            yy += int(cf.size * 1.15)
        scroll = ov.drop_shadow(scroll.rotate(2, expand=True, resample=Image.BICUBIC), blur=6)
        bg.alpha_composite(scroll, (TW - scroll.width + 10, TH - scroll.height + 10))

    rgb = bg.convert("RGB")
    rgb.save(out, quality=92, optimize=True)
    q = 92
    while out.stat().st_size > 1_900_000 and q > 60:  # YouTube limit is 2 MB
        q -= 8
        rgb.save(out, quality=q, optimize=True)
    return out


def make_thumbnail(script, cfg, workdir: Path) -> Path:
    bg = make_background(script, cfg, workdir)
    return compose(script, bg, workdir / "thumbnail.jpg")
