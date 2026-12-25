"""Vertical (9:16) story Short from narration + still images, rendered with eased zoom/pan only.

    python tools/short/make_short.py SPEC.json OUT.mp4

SPEC (see tools/short/dadur_diary.json):
  audio      narration file; phrases are timed against it
  title      persistent hook title at the top
  phrases    [{"t0", "t1", "text"}]: spoken phrases (from silence detection), shown as word-highlight captions
  shots      [{"img", "t0", "t1", "move": push|pull|pan_up|pan_down|pan_left|pan_right|punch, "focus": [x, y],
               "grade": none|sepia|bw_photo, "bg": image under a bw_photo}]
  overlays   [{"text", "t0", "t1", "style": stamp|endcard}]
  flash      [t, ...] white flash + bass hit; tail: seconds after the narration for the end card
Sound: synthesised rain ambience, a low suspense drone, heartbeat build and a riser into each flash
(everything generated here: no third-party audio).
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "assets/fonts"
W, H, FPS, SR = 1080, 1920, 30, 48000
L = {"cap_size": 96, "cap_y": 0.705, "title_y": 230, "stamp_y": 0.40, "end_y": 0.64}
L_PORTRAIT = dict(L)
XFADE = 0.22
YELLOW = (255, 214, 64)


def font(name, size, var=None):
    f = ImageFont.truetype(str(FONTS / name), size, layout_engine=ImageFont.Layout.RAQM)
    if var:
        try:
            f.set_variation_by_name(var)
        except Exception:  # noqa: BLE001
            pass
    return f


# ----------------------------------------------------------------------------- images
def load_shot(sh) -> Image.Image:
    img = Image.open(ROOT / sh["img"]).convert("RGB")
    img = img.crop((0, 0, img.width, int(img.height * 0.955)))  # generator watermark strip at the bottom
    img = night_lift(img)
    grade = sh.get("grade", "none")
    if grade == "sepia":
        g = ImageOps.grayscale(img)
        img = ImageOps.colorize(g, black=(38, 24, 12), white=(250, 226, 180), mid=(150, 108, 64))
        img = ImageEnhance.Contrast(img).enhance(1.08)
    base = cover(img, int(W * 1.22), int(H * 1.22), sh.get("crop_fx", 0.5), sh.get("crop_fy", 0.3))
    if grade == "bw_photo":  # faded B&W print with a white border, tilted, on another image
        bg = cover(Image.open(ROOT / sh["bg"]).convert("RGB"), int(W * 1.22), int(H * 1.22))
        bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(6))).enhance(0.55)
        p = ImageOps.grayscale(img).convert("RGB")
        p = ImageEnhance.Contrast(p).enhance(0.82)
        p = Image.blend(p, Image.new("RGB", p.size, (235, 225, 205)), 0.18)
        pw = int(base.width * 0.56)
        p = p.resize((pw, int(pw * p.height / p.width)), Image.LANCZOS)
        rng = np.random.default_rng(3)  # scratches + dust
        d = ImageDraw.Draw(p)
        for _ in range(60):
            x, y = rng.integers(0, p.width), rng.integers(0, p.height)
            d.line([(x, y), (x + rng.integers(-3, 4), y + rng.integers(20, 120))], fill=(225, 220, 210), width=1)
        b = 26
        card = Image.new("RGB", (p.width + 2 * b, p.height + 2 * b + 60), (238, 232, 218))
        card.paste(p, (b, b))
        card = card.rotate(-4, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0))
        mask = card.convert("L").point(lambda v: 255 if v > 8 else 0)
        sh_ = Image.new("L", card.size, 0)
        sh_.paste(mask, (0, 0))
        shadow = Image.new("RGB", card.size, (0, 0, 0))
        x0, y0 = (bg.width - card.width) // 2, (bg.height - card.height) // 2 + int(bg.height * 0.04)
        bg.paste(shadow, (x0 + 18, y0 + 24), sh_.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 0.6))
        bg.paste(card, (x0, y0), mask)
        base = bg
    base = base.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    return base


def night_lift(img):
    """Murky night pictures (mean luma under ~0.24) are lifted toward 0.30 with a gentle gamma, so faces read on
    a phone while it still looks like night (owner review, Dec 2026: several night shots were near-black)."""
    import numpy as np
    a = np.asarray(img).astype(np.float32) / 255.0
    lum = float((0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]).mean())
    if lum >= 0.24:
        return img
    g = float(np.clip(np.log(0.30) / np.log(max(lum, 0.04)), 0.62, 1.0))
    return Image.fromarray((np.power(a, g) * 255).clip(0, 255).astype(np.uint8))


def cover(img, w, h, fx=0.5, fy=0.3):
    """fy: where the vertical slice sits (0 = top). 0.3 keeps more of the top, where heads are (0.45 cut them)."""
    s = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x = min(max(int(fx * img.width - w / 2), 0), img.width - w)  # fx: centre of the slice kept (portrait from wide)
    y = int((img.height - h) * fy)
    return img.crop((x, y, x + w, y + h))


def ease(p):
    return p * p * (3 - 2 * p)


def view(sh, base, p):
    """Crop rectangle (cx, cy, scale) at progress p for the shot's camera move."""
    fx, fy = sh.get("focus", [0.5, 0.5])
    e = ease(min(max(p, 0), 1))
    mv = sh.get("move", "push")
    z0, z1, dx, dy = 1.0, 1.15, 0.0, 0.0
    if mv == "pull":
        z0, z1 = 1.17, 1.0
    elif mv == "punch":  # quick snap-in, then a slow creep
        z0, z1 = 1.0, 1.10
        e = min(1.0, (1 - (1 - min(p / 0.18, 1)) ** 3) * 0.6 + 0.4 * ease(p))
    elif mv.startswith("pan"):
        z0 = z1 = 1.12
        dx = {"pan_left": 0.06, "pan_right": -0.06}.get(mv, 0) * (1 - 2 * e)
        dy = {"pan_up": 0.05, "pan_down": -0.05}.get(mv, 0) * (1 - 2 * e)
    if "zoom" in sh:  # explicit [start, end] zoom, e.g. to frame out part of an image
        z0, z1 = sh["zoom"]
    z = z0 + (z1 - z0) * e
    cx = 0.5 + (fx - 0.5) * (z - 1) / max(z, 1e-6) * 2 + dx
    cy = 0.5 + (fy - 0.5) * (z - 1) / max(z, 1e-6) * 2 + dy
    if "cy" in sh:  # height of the camera, 0 = top edge of the picture, 1 = bottom edge ("focus" only bites when zoomed in)
        vh = H / z / base.height
        cy = vh / 2 + float(sh["cy"]) * (1 - vh) + dy
    return cx, cy, z


def render_shot(sh, base, p):
    cx, cy, z = view(sh, base, p)
    vw, vh = W / z, H / z  # the base is 1.22x the frame: room to pan at zoom 1
    x0 = min(max(cx * base.width - vw / 2, 0), base.width - vw)
    y0 = min(max(cy * base.height - vh / 2, 0), base.height - vh)
    # affine: output pixel (u, v) -> source (x0 + u * vw/W, y0 + v * vh/H): sub-pixel smooth motion
    return base.transform((W, H), Image.AFFINE, (vw / W, 0, x0, 0, vh / H, y0), resample=Image.BICUBIC)


# ----------------------------------------------------------------------------- text
def text_img(text, f, fill, stroke=8, stroke_fill=(0, 0, 0)):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    b = d.textbbox((0, 0), text, font=f, stroke_width=stroke, language="bn")
    im = Image.new("RGBA", (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), text, font=f, fill=fill, stroke_width=stroke,
                            stroke_fill=stroke_fill, language="bn")
    return im


@lru_cache(maxsize=256)
def subtitle_img(text: str):
    """Film-style subtitle: whole phrase, white on a soft translucent plate, wrapped to two lines."""
    f = font("HindSiliguri-SemiBold.ttf" if (FONTS / "HindSiliguri-SemiBold.ttf").exists() else "HindSiliguri-Bold.ttf",
             L["sub_size"])
    words, lines, cur = text.split(), [], ""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and d.textlength(trial, font=f, language="bn") > W * 0.70:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    if len(lines) > 2:  # rebalance into two lines
        half = len(words) // 2
        lines = [" ".join(words[:half]), " ".join(words[half:])]
    parts = [text_img(x, f, (255, 255, 255), stroke=3, stroke_fill=(20, 12, 6)) for x in lines]
    pw, ph = max(p.width for p in parts) + 56, sum(p.height for p in parts) + 8 * (len(parts) - 1) + 26
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=14, fill=(10, 6, 2, 120))
    y = 13
    for p in parts:
        im.alpha_composite(p, ((pw - p.width) // 2, y))
        y += p.height + 8
    return im


@lru_cache(maxsize=4)
def titlecard_img(text, sub):
    """Cinematic title card: big serif-ish title between thin gold rules, small subtitle line."""
    f = font("BalooDa2.ttf", 118, "ExtraBold")
    fs = font("HindSiliguri-SemiBold.ttf", 58)
    gold = (236, 200, 120)
    t = text_img(text, f, (255, 246, 228), stroke=4, stroke_fill=(30, 18, 8))
    s2 = text_img(sub, fs, gold, stroke=2, stroke_fill=(30, 18, 8)) if sub else None
    w = max(t.width, s2.width if s2 else 0) + 120
    h = t.height + (s2.height + 40 if s2 else 0) + 80
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1 = (W - w) // 2, (W + w) // 2
    d.line([(x0, 10), (x1, 10)], fill=gold + (230,), width=3)
    d.line([(x0, h - 10), (x1, h - 10)], fill=gold + (230,), width=3)
    for x in (x0, x1):  # small diamonds at the rule ends
        d.polygon([(x, 2), (x + 8, 10), (x, 18), (x - 8, 10)], fill=gold + (230,))
        d.polygon([(x, h - 18), (x + 8, h - 10), (x, h - 2), (x - 8, h - 10)], fill=gold + (230,))
    im.alpha_composite(t, ((W - t.width) // 2, 34))
    if s2:
        im.alpha_composite(s2, ((W - s2.width) // 2, 34 + t.height + 22))
    return im


def chunks_of(phrases):
    """Caption chunks of up to 3 words, each word timed in proportion to its length inside its phrase."""
    out = []
    for ph in phrases:
        words = ph["text"].split()
        lens = [len(w) + 1 for w in words]
        tot, acc, times = sum(lens), 0, []
        for L in lens:
            a = ph["t0"] + (ph["t1"] - ph["t0"]) * acc / tot
            acc += L
            times.append((a, ph["t0"] + (ph["t1"] - ph["t0"]) * acc / tot))
        n = len(words)
        k = 0
        while k < n:
            m = 3 if n - k > 4 else (n - k if n - k <= 3 else 2)
            idx = list(range(k, k + m))
            out.append({"words": [words[i] for i in idx], "times": [times[i] for i in idx],
                        "t0": times[idx[0]][0], "t1": times[idx[-1]][1]})
            k += m
    for a, b in zip(out, out[1:]):  # hold each chunk until the next one starts (no flicker in short pauses)
        if b["t0"] - a["t1"] < 0.9:
            a["t1"] = b["t0"]
    return out


@lru_cache(maxsize=256)
def caption_img(words: tuple, active: int):
    f = font("HindSiliguri-Bold.ttf", L["cap_size"])
    parts = [text_img(w, f, YELLOW if i == active else (255, 255, 255), stroke=10) for i, w in enumerate(words)]
    gap = 26
    lines, cur, cw = [], [], 0  # wrap to 2 lines when wide
    for p in parts:
        if cur and cw + gap + p.width > W - 120:
            lines.append(cur)
            cur, cw = [], 0
        cur.append(p)
        cw += p.width + (gap if len(cur) > 1 else 0)
    lines.append(cur)
    lh = max(p.height for p in parts)
    im = Image.new("RGBA", (W, lh * len(lines) + 10 * (len(lines) - 1)), (0, 0, 0, 0))
    for li, ln in enumerate(lines):
        tw = sum(p.width for p in ln) + gap * (len(ln) - 1)
        x = (W - tw) // 2
        for p in ln:
            im.alpha_composite(p, (x, li * (lh + 10) + (lh - p.height)))
            x += p.width + gap
    return im


@lru_cache(maxsize=8)
def title_img(text):
    f = font("BalooDa2.ttf", 66, "ExtraBold")
    t = text_img(text, f, (255, 255, 255), stroke=0)
    pad = 34
    if t.width > W - 2 * pad - 60:  # too wide: two balanced lines (break after "…" when there is one)
        if "…" in text:
            a_, b_ = text.split("…", 1)
            parts = [a_.strip() + "…", b_.strip()]
        else:
            w = text.split()
            k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
            parts = [" ".join(w[:k]), " ".join(w[k:])]
        size = 66
        while size > 40:
            f = font("BalooDa2.ttf", size, "ExtraBold")
            ls = [text_img(x, f, (255, 255, 255) if i == 0 else YELLOW, stroke=0) for i, x in enumerate(parts)]
            if max(l.width for l in ls) <= W - 2 * pad - 60:
                break
            size -= 4
        t = Image.new("RGBA", (max(l.width for l in ls), sum(l.height for l in ls)), (0, 0, 0, 0))
        y = 0
        for l in ls:
            t.alpha_composite(l, ((t.width - l.width) // 2, y))
            y += l.height
    box = Image.new("RGBA", (t.width + 2 * pad, t.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((0, 0, box.width - 1, box.height - 1), radius=30, fill=(170, 20, 30, 225))
    box.alpha_composite(t, (pad, pad // 2))
    return box


POP_AT = {"top_left": (0.25, 0.2), "top_right": (0.75, 0.2), "left": (0.24, 0.42), "right": (0.76, 0.42),
          "center": (0.5, 0.36)}


def drop_shadow_rgba(im):
    from PIL import ImageFilter
    sh = Image.new("RGBA", (im.width + 24, im.height + 24), (0, 0, 0, 0))
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.6))
    sh.paste((0, 0, 0, 255), (12, 16), a)
    sh.alpha_composite(im, (4, 4))
    return sh


@lru_cache(maxsize=64)
def overlay_img(text, style):
    if style == "place":  # small place / date line, lower left, like a documentary caption
        f = font("HindSiliguri-SemiBold.ttf", 60)
        t = text_img(text, f, (255, 242, 214), stroke=3, stroke_fill=(25, 15, 6))
        im = Image.new("RGBA", (t.width + 48, t.height + 34), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=10, fill=(12, 8, 4, 140))
        d.rectangle((0, 0, 7, im.height - 1), fill=(236, 200, 120, 240))  # gold bar on the left
        im.alpha_composite(t, (28, 15))
        return im
    if style == "pop":  # an on-screen word or number that lands with the narration ("৩ বার!", "রাত ২টো")
        f = font("BalooDa2.ttf", 118, "ExtraBold")
        lines = [text_img(x, f, YELLOW if i == 0 else (255, 255, 255), stroke=11) for i, x in enumerate(text.split("\n"))]
        im = Image.new("RGBA", (max(l.width for l in lines) + 30, sum(l.height for l in lines) + 30), (0, 0, 0, 0))
        y = 10
        for l in lines:
            im.alpha_composite(l, (15, y))
            y += l.height - 12
        return drop_shadow_rgba(im)
    if style == "stamp":  # a date, typewriter-like, on the flashback
        f = font("NotoSerifBengali.ttf", 170)
        return text_img(text, f, (250, 232, 190), stroke=6, stroke_fill=(40, 24, 10))
    f = font("BalooDa2.ttf", 84, "ExtraBold")
    lines = [text_img(x, f, (255, 255, 255) if i == 0 else YELLOW, stroke=9) for i, x in enumerate(text.split("\n"))]
    im = Image.new("RGBA", (W, sum(l.height for l in lines) + 24 * (len(lines) - 1)), (0, 0, 0, 0))
    y = 0
    for l in lines:
        im.alpha_composite(l, ((W - l.width) // 2, y))
        y += l.height + 24
    return im


def story_events(frame, events, t):
    """Moments the eye should feel, on the exact sound (owner, 23 Dec 2026): a jolt on a knock or a fright, a
    lightning double-flicker on thunder, a slow pulse with a heartbeat. Small: a few pixels, a few tenths of a second."""
    act = [e for e in events if e["t"] <= t < e["t"] + e.get("dur", 0.6)]
    if not act:
        return frame
    import math
    a = np.asarray(frame, np.float32)
    for e in act:
        u = t - e["t"]
        if e["kind"] == "jolt":
            k = math.exp(-u * 9) * math.sin(u * 55)
            frame = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            frame = frame.transform((W, H), Image.AFFINE, (1, 0, -k * 7 * e.get("gain", 1), 0, 1, k * 4 * e.get("gain", 1)),
                                    resample=Image.BILINEAR)
            a = np.asarray(frame, np.float32)
        elif e["kind"] == "lightning":
            f = max(0.0, 1 - u / 0.12) + 0.7 * max(0.0, 1 - abs(u - 0.32) / 0.1)
            a = a + (np.array([225, 235, 255], np.float32) - a) * min(1.0, f) * 0.55
        elif e["kind"] == "pulse":
            beat = math.exp(-((u % 0.85) / 0.09) ** 2)
            z = 1 + 0.012 * beat
            frame = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            frame = frame.transform((W, H), Image.AFFINE, (1 / z, 0, W * (1 - 1 / z) / 2, 0, 1 / z, H * (1 - 1 / z) / 2),
                                    resample=Image.BILINEAR)
            a = np.asarray(frame, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def vignette():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1.0 - 0.42 * np.clip(r - 0.55, 0, None) ** 1.6, 0.45, 1.0)[..., None].astype(np.float32)


# ----------------------------------------------------------------------------- sound design
def sound(spec, total, voice: Path, out: Path):
    rng = np.random.default_rng(7)
    n = int(total * SR)
    t = np.arange(n) / SR
    # rain: pink-ish noise, band-limited, with random drop transients
    wn = rng.standard_normal(n).astype(np.float32)
    k = np.fft.rfftfreq(n, 1 / SR)
    spec_ = np.fft.rfft(wn) / np.maximum(k, 40) ** 0.5
    spec_[(k < 300) | (k > 9000)] *= 0.15
    rain = np.fft.irfft(spec_, n).astype(np.float32)
    rain /= np.abs(rain).max() + 1e-9
    drops = np.zeros(n, np.float32)
    for i in rng.integers(0, n - 2000, int(total * 9)):
        drops[i:i + 600] += rng.uniform(0.2, 0.6) * np.exp(-np.arange(600) / 80) * rng.standard_normal(600)
    amb = 0.11 * rain + 0.05 * drops
    # suspense drone: D minor pad (D2, A2, F3) with slow swells
    pad = sum(a * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.07 * t * (i + 1)))
              for i, (f, a) in enumerate([(73.42, 0.5), (110.0, 0.32), (174.6, 0.18), (146.8, 0.12)]))
    pad *= (0.65 + 0.35 * np.sin(2 * np.pi * t / 9.0)) * 0.10
    music = pad.astype(np.float32)
    if spec.get("score") == "tanpura":  # calm Indian drone score (bvg/music.py); no rain
        sys.path.insert(0, str(ROOT))
        from bvg.music import synth_score
        import soundfile as sf
        tmpm = out.with_suffix(".score.wav")
        synth_score(total, tmpm, seed=spec.get("seed", 3))
        sc, _ = sf.read(tmpm, dtype="float32")
        tmpm.unlink()
        sc = sc.mean(1) if sc.ndim > 1 else sc
        music = np.zeros(n, np.float32)
        music[: min(n, len(sc))] = float(spec.get("score_gain", 0.32)) * sc[:n]
        amb *= 0.0
    if spec.get("score") == "cues":  # story score with moods + sound effects (bvg/score.py)
        sys.path.insert(0, str(ROOT))
        from bvg.score import render_score
        import soundfile as sf
        tmpm = out.with_suffix(".score.wav")
        render_score(spec["cues"], spec.get("sfx", []), total, tmpm, seed=spec.get("seed", 3),
                     rotation=spec.get("rotation"))
        sc, _ = sf.read(tmpm, dtype="float32")
        tmpm.unlink()
        music = np.zeros((n, 2), np.float32)
        music[: min(n, len(sc))] = float(spec.get("score_gain", 0.32)) * sc[:n]
        amb = np.zeros((n, 2), np.float32)
    # heartbeat build before the reveal, a riser into each flash, then a sub boom
    for fl in spec.get("flash", []):
        hb0 = fl - 5.0
        bt = hb0
        while bt < fl - 0.35:
            for off, amp in ((0, 1.0), (0.22, 0.7)):
                i = int((bt + off) * SR)
                L = int(0.18 * SR)
                if 0 <= i < n - L:
                    tt = np.arange(L) / SR
                    music[i:i + L] += 0.30 * amp * np.sin(2 * np.pi * 52 * tt) * np.exp(-tt / 0.05)
            bt += max(0.42, 0.85 - (bt - hb0) * 0.09)
        i0, i1 = int((fl - 1.8) * SR), int(fl * SR)
        tt = np.arange(i1 - i0) / SR
        riser = rng.standard_normal(i1 - i0) * (tt / tt[-1]) ** 2.5
        riser = np.convolve(riser, np.ones(12) / 12, "same")
        music[i0:i1] += 0.20 * riser.astype(np.float32)
        L = int(2.5 * SR)
        tt = np.arange(L) / SR
        boom = np.sin(2 * np.pi * (60 * np.exp(-tt * 1.5) + 28) * tt) * np.exp(-tt / 0.8)
        music[i1:i1 + L] += 0.45 * boom[: n - i1].astype(np.float32)
        amb[i1:i1 + int(0.9 * SR)] *= np.linspace(0.1, 1, int(0.9 * SR))[: n - i1]
    bed = amb + music if music.ndim == 2 else np.stack([amb + music, amb * 0.92 + music], 1)
    bed[: int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))[:, None]
    bed[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
    tmp = out.with_suffix(".bed.wav")
    import wave
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(bed, -1, 1) * 32767).astype(np.int16).tobytes())
    voice, pan = str(ROOT / spec["audio"]), "c0=c0|c1=c0"
    if spec.get("sting"):  # the channel's closing theme, added to the voice track so it is not ducked and the bed is
        from bvg.score import signature, _asset
        v = _asset(voice)
        fr = np.sqrt(np.mean(v[: len(v) // 2400 * 2400, 0].reshape(-1, 2400) ** 2, 1))  # 50 ms frames
        sig = signature(float(np.sqrt(np.mean(fr[fr > 0.01] ** 2))))
        if sig is not None:
            v = np.repeat(v[:, :1], 2, 1)
            p = int(spec["sting"]["t0"] * SR)
            v = np.concatenate([v, np.zeros((max(0, p + len(sig) - len(v)), 2), np.float32)])
            v[p:p + len(sig)] += sig
            voice, pan = str(out.with_suffix(".voice.wav")), "c0=c0|c1=c1"
            with wave.open(voice, "wb") as w:
                w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
                w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes())
    # voice up front; bed ducked under it (sidechain), loudness normalised for Shorts (-14 LUFS)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", str(tmp), "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|{pan},apad,asplit=2[v][sc];"
                    f"[1:a][sc]sidechaincompress=threshold=0.03:ratio={spec.get('duck_ratio', 6)}:attack=20:release={spec.get('duck_release', 400)}[b];"
                    "[v][b]amix=inputs=2:duration=longest:weights='1 0.5':normalize=0,"
                    f"atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[a]",
                    "-map", "[a]", "-ar", str(SR), str(out)], check=True)
    tmp.unlink()
    if voice.endswith(".voice.wav"):
        Path(voice).unlink()


# ----------------------------------------------------------------------------- main
def main(spec_path, out_path):
    global W, H
    spec = json.loads(Path(spec_path).read_text())
    W, H = 1080, 1920  # portrait unless the spec says landscape (a long video rendered earlier must not leak)
    L.clear()
    L.update(L_PORTRAIT)
    for fn in list(globals().values()):  # cached text and vignette images depend on the frame size
        if callable(getattr(fn, "cache_clear", None)):
            fn.cache_clear()
    if spec.get("format") == "landscape":
        W, H = 1920, 1080
        L.update({"cap_size": 62, "cap_y": 0.885, "title_y": 60, "stamp_y": 0.42, "end_y": 0.50})
    L.update(spec.get("layout", {}))
    out = Path(out_path)
    phrases = spec["phrases"]
    total = phrases[-1]["t1"] + spec.get("tail", 2.0)
    shots = spec["shots"]
    for sh in shots:
        sh.setdefault("img", f'{spec.get("img_dir", "")}/{sh.get("id")}.jpg')
    for a, b in zip(shots, shots[1:]):
        a.setdefault("t1", b["t0"])
    shots[-1]["t1"] = total
    bases = [load_shot(s) for s in shots]
    lives = [None] * len(shots)
    if spec.get("animate"):  # living pictures: blinks, breathing, flame flicker, dust (tools/short/animate.py)
        try:
            sys.path.insert(0, str(Path(__file__).parent))
            import animate
            made = {}
            for k, s in enumerate(shots):
                lv = s.get("live", {})
                key = (s["img"], s.get("grade"), s.get("crop_fx"), s.get("crop_fy"), json.dumps(lv, sort_keys=True))
                if key not in made:
                    made[key] = animate.Living(bases[k], people=bool(lv.get("people", True)) and
                                               s.get("grade", "none") not in ("bw_photo",),
                                               tremble=float(lv.get("tremble", 0)), seed=k + 7,
                                               lights=bool(lv.get("lights", True)),
                                               birds=bool(lv.get("birds", False)),
                                               parallax=float(lv.get("parallax", spec.get("parallax", 1.0))),
                                               **{k: bool(lv.get(k, False)) for k in
                                                  ("water", "wind", "stars", "fog", "fireflies", "ghost",
                                                   "sway", "dusk")},
                                               window=lv.get("window"))
                    print("animated", s["img"], "layers", len(made[key].layers), "faces", len(made[key].lms),
                          "flames", len(made[key].flames), flush=True)
                lives[k] = None if made[key].still else made[key]
        except Exception as e:  # noqa: BLE001  (a missing library must not stop the video: it stays still)
            print("animation off:", e, flush=True)
            lives = [None] * len(shots)

    def live_base(k, t):
        if lives[k] is None:
            return bases[k]
        return Image.fromarray(lives[k].frame(max(0.0, t - shots[k]["t0"])))
    caps = chunks_of(phrases)
    vig = vignette()
    rng = np.random.default_rng(1)
    grain = [rng.normal(0, float(spec.get("grain", 2.2)), (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
    title = title_img(spec["title"]) if spec.get("title") and spec.get("title_style") != "card" else None
    card = (titlecard_img(spec["title"], spec.get("title_sub", ""))
            if spec.get("title_style") == "card" and spec.get("card_t") else None)  # no pause for it: no card
    subs = spec.get("caption_style") == "subtitle"
    L.setdefault("sub_size", 50)
    flashes = spec.get("flash", [])
    audio = out.with_suffix(".audio.wav")
    sound(spec, total, ROOT / spec["audio"], audio)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(audio), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "22", "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], stdin=subprocess.PIPE)
    nf = int(total * FPS)
    for fi in range(nf):
        t = fi / FPS
        i = max(k for k, s in enumerate(shots) if s["t0"] <= t) if t >= shots[0]["t0"] else 0
        s = shots[i]
        frame = render_shot(s, live_base(i, t), (t - s["t0"]) / (s["t1"] - s["t0"]))
        frame = story_events(frame, spec.get("events", []), t)
        if i > 0 and t - s["t0"] < XFADE and not s.get("cut"):  # short dissolve from the previous shot
            pv = shots[i - 1]
            prev = render_shot(pv, live_base(i - 1, t), (t - pv["t0"]) / (pv["t1"] - pv["t0"]))
            frame = Image.blend(prev, frame, (t - s["t0"]) / XFADE)
        a = np.asarray(frame, np.float32) * vig
        for k, sx in enumerate(shots):  # dip to black into shots marked "fade" (a change of time / place)
            if sx.get("fade") and k > 0:
                d_ = abs(t - sx["t0"])
                if d_ < 0.55:
                    a *= (d_ / 0.55) ** 1.5
        if card is not None:  # darken under the title card
            c0, c1 = spec["card_t"]
            if c0 <= t < c1:
                a *= 1 - 0.38 * min(1, (t - c0) / 0.6, (c1 - t) / 0.6)
        g = grain[fi % len(grain)]
        a += np.repeat(np.repeat(g, 2, 0), 2, 1)
        for fl in flashes:  # white flash
            if 0 <= t - fl < 0.35:
                a = a + (255 - a) * (1 - (t - fl) / 0.35) ** 2
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        if title is not None and spec.get("title_until", 1e9) > t:
            img.alpha_composite(title, ((W - title.width) // 2, L["title_y"]))
        for ov in spec.get("overlays", []):
            if ov["t0"] <= t < ov["t1"]:
                o = overlay_img(ov["text"], ov.get("style", "endcard"))
                fade = min(1, (t - ov["t0"]) / 0.25, (ov["t1"] - t) / 0.25)
                if ov.get("style") == "place":
                    pos = (70, int(H * 0.80) - o.height)
                elif ov.get("style") == "pop":
                    sc = 1.0 + 0.3 * max(0.0, 1 - (t - ov["t0"]) / 0.18) ** 2
                    if sc > 1.001:
                        o = o.resize((int(o.width * sc), int(o.height * sc)), Image.LANCZOS)
                    px, py = POP_AT.get(ov.get("pos", "top_left"), POP_AT["top_left"])
                    pos = (int(min(max(px * W - o.width / 2, 30), W - o.width - 30)),
                           int(min(max(py * H - o.height / 2, 30), H * 0.72 - o.height)))  # stay above subtitles
                elif ov.get("style") == "stamp":
                    sc = 1.25 - 0.25 * min(1, (t - ov["t0"]) / 0.2)
                    o = o.resize((int(o.width * sc), int(o.height * sc)), Image.LANCZOS)
                    pos = ((W - o.width) // 2, int(H * L["stamp_y"]) - o.height // 2)
                else:
                    pos = (0, int(H * L["end_y"]) - o.height // 2)
                if fade < 1:
                    o = o.copy()
                    o.putalpha(o.getchannel("A").point(lambda v, f=fade: int(v * f)))
                img.alpha_composite(o, pos)
        if card is not None:
            c0, c1 = spec["card_t"]
            if c0 <= t < c1:
                fade = min(1, (t - c0) / 0.6, (c1 - t) / 0.6)
                sc = 1.0 + 0.04 * (t - c0) / (c1 - c0)
                o = card.resize((int(card.width * sc), int(card.height * sc)), Image.BICUBIC)
                o.putalpha(o.getchannel("A").point(lambda v, f=fade: int(v * f)))
                img.alpha_composite(o, ((W - o.width) // 2, (H - o.height) // 2))
        if subs:
            for ph in phrases:
                if ph["t0"] - 0.05 <= t < ph["t1"] + 0.25 and not (card is not None and spec["card_t"][0] <= t < spec["card_t"][1]) \
                        and not any(ov["t0"] <= t < ov["t1"] and ov.get("style") == "endcard" for ov in spec.get("overlays", [])):
                    si = subtitle_img(ph["text"])
                    fade = min(1, (t - ph["t0"] + 0.05) / 0.12, (ph["t1"] + 0.25 - t) / 0.12)
                    if fade < 1:
                        si = si.copy()
                        si.putalpha(si.getchannel("A").point(lambda v, f=fade: int(v * f)))
                    img.alpha_composite(si, ((W - si.width) // 2, int(H * 0.93) - si.height))
                    break
        for c in ([] if subs or spec.get("caption_style") == "none" else caps):
            if c["t0"] <= t < c["t1"] and not any(ov["t0"] <= t < ov["t1"] and ov.get("style") == "endcard"
                                                  for ov in spec.get("overlays", [])):
                act = next((k for k, (a0, a1) in enumerate(c["times"]) if a0 <= t < a1), len(c["words"]) - 1)
                ci = caption_img(tuple(c["words"]), act)
                pop = min(1, (t - c["t0"]) / 0.10)
                sc = 0.88 + 0.12 * (1 - (1 - pop) ** 2)
                if sc < 0.999:
                    ci = ci.resize((int(ci.width * sc), int(ci.height * sc)), Image.BILINEAR)
                img.alpha_composite(ci, ((W - ci.width) // 2, int(H * L["cap_y"]) - ci.height // 2))
                break
        ff.stdin.write(img.convert("RGB").tobytes())
        if fi % 150 == 0:
            print(f"frame {fi}/{nf}", flush=True)
    ff.stdin.close()
    ff.wait()
    audio.unlink(missing_ok=True)
    print(out, f"{total:.2f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
