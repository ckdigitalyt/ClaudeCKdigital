"""Living pictures: free, local animation of a still painting (owner approved the demo, 23 Dec 2026).

The people in a picture are cut out (rembg) and breathe and sway a fraction of a degree over an inpainted
background; their eyes blink (MediaPipe face landmarks); lantern and lamp flames flicker; dust drifts. A shot
marked "tremble" (a terrified, paralysed close-up) shakes slightly and does not blink.
Mouths never move (owner, 23 Dec 2026: animated talking mouths do not look good).

2.5D depth parallax (owner, 23 Dec 2026: "deep research how best to animate the images"): a depth map from
Depth Anything V2 Small (ONNX, CPU, about a second a picture) lets a slow camera drift move near things more than
far things, so every painting gains real depth: the standard free technique for illustrated story videos (as in
DepthFlow). The drift is small (about 1% of the width) so painted edges never tear.

Everything is optional: when a library or model is missing, or a picture has no person or face, the picture
just gets what it can (at worst it stays still). Used by make_short.py when the spec has "animate": true.
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np

MODEL = Path(os.environ.get("FACE_MODEL", Path.home() / ".cache/face_landmarker.task"))
FACE_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task"
_DET = None
_REMBG = None
_DEPTH = None
DEPTH_MODEL = Path(os.environ.get("DEPTH_MODEL", Path.home() / ".cache/depth/da2s.onnx"))
DEPTH_URL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model_quantized.onnx"


def _cv2():
    import cv2
    return cv2


def _detector():
    global _DET
    if _DET is None:
        import mediapipe as mp  # noqa: F401
        from mediapipe.tasks.python import BaseOptions, vision
        if not MODEL.exists():
            import requests
            MODEL.parent.mkdir(parents=True, exist_ok=True)
            MODEL.write_bytes(requests.get(FACE_URL, timeout=120).content)
        _DET = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(MODEL)), num_faces=4))
    return _DET


def faces(rgb: np.ndarray) -> list[np.ndarray]:
    import mediapipe as mp
    h, w = rgb.shape[:2]
    r = _detector().detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    out = [np.array([[p.x * w, p.y * h] for p in fl], np.float32) for fl in r.face_landmarks]
    return [f for f in out if np.linalg.norm(f[33] - f[133]) > 7]  # eyes too small to blink visibly: skip


def person_mask(rgb: np.ndarray) -> np.ndarray:
    global _REMBG
    from PIL import Image
    from rembg import new_session, remove
    if _REMBG is None:
        _REMBG = new_session("u2net")
    m = np.array(remove(Image.fromarray(rgb), session=_REMBG, only_mask=True))
    return (m > 128).astype(np.uint8) * 255


def depth_map(rgb: np.ndarray) -> np.ndarray:
    """Relative depth, 0 far .. 1 near, smoothed so the parallax bends painted edges instead of tearing them."""
    global _DEPTH
    cv2 = _cv2()
    if _DEPTH is None:
        import onnxruntime as ort
        if not DEPTH_MODEL.exists():
            import requests
            DEPTH_MODEL.parent.mkdir(parents=True, exist_ok=True)
            DEPTH_MODEL.write_bytes(requests.get(DEPTH_URL, timeout=300).content)
        _DEPTH = ort.InferenceSession(str(DEPTH_MODEL), providers=["CPUExecutionProvider"])
    h, w = rgb.shape[:2]
    sw, sh = 518, int(round(518 * h / w / 14)) * 14
    x = cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = _DEPTH.run(None, {"pixel_values": x})[0][0]
    lo, hi = np.percentile(d, 2), np.percentile(d, 98)
    d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(d, (0, 0), max(2.0, w / 220))


def flames(rgb: np.ndarray) -> list:
    """Small very bright warm spots (lantern and lamp flames)."""
    cv2 = _cv2()
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 2] > 235) & (hsv[..., 1] > 60) & (hsv[..., 0] < 35)).astype(np.uint8)
    n, _, st, cen = cv2.connectedComponentsWithStats(m)
    area = rgb.shape[0] * rgb.shape[1]
    return [tuple(cen[i]) for i in range(1, n) if 30 < st[i, cv2.CC_STAT_AREA] < area * 0.006][:4]


def blink(fr: np.ndarray, lm: np.ndarray, amt: float) -> None:
    """Close both eyes by amt (0 open .. 1 shut), in place. Painted eyes are larger than the landmark contour, so
    the lid is an enlarged ellipse filled with cheek-coloured skin from the top down, with a lash line."""
    if amt <= 0.02:
        return
    cv2 = _cv2()
    H, W = fr.shape[:2]
    for c0, c1, up, lo in ((33, 133, 159, 145), (362, 263, 386, 374)):
        p0, p1 = lm[c0], lm[c1]
        cx = float((p0[0] + p1[0]) / 2)
        cy = float((lm[up][1] + lm[lo][1]) / 2)
        ew = float(np.linalg.norm(p1 - p0)) * 0.78
        eh = max(ew * 0.62, abs(float(lm[lo][1] - lm[up][1])) * 1.25)
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        pad = int(ew * 1.3 + 4)
        x0, x1 = max(0, int(cx) - pad), min(W, int(cx) + pad)
        y0, y1 = max(0, int(cy) - pad), min(H, int(cy + eh * 2) + pad)
        cheek = fr[int(cy + eh * 1.1):int(cy + eh * 1.9), int(cx - ew * 0.4):int(cx + ew * 0.4)]
        if cheek.size == 0 or x1 - x0 < 4 or y1 - y0 < 4:
            continue
        skin = np.median(cheek.reshape(-1, 3), 0).astype(np.float32) * 0.92  # lids sit a little in shadow
        m = np.zeros((y1 - y0, x1 - x0), np.float32)
        cv2.ellipse(m, (int(cx - x0), int(cy - y0)), (max(1, int(ew)), max(1, int(eh))), ang, 0, 360, 1, -1)
        cut = cy - eh + 2 * eh * min(1.0, amt)
        m[max(0, int(cut - y0)):] = 0
        m = cv2.GaussianBlur(m, (0, 0), max(1.0, eh * 0.12))[..., None]
        roi = fr[y0:y1, x0:x1].astype(np.float32)
        fr[y0:y1, x0:x1] = (roi * (1 - m) + skin * m).astype(np.uint8)
        if amt > 0.6:
            ly = min(cut, cy + eh * 0.25)
            pts = np.array([[cx - ew * 0.95, ly - eh * 0.15], [cx - ew * 0.5, ly + eh * 0.12], [cx, ly + eh * 0.2],
                            [cx + ew * 0.5, ly + eh * 0.12], [cx + ew * 0.95, ly - eh * 0.15]], np.float32)
            R = cv2.getRotationMatrix2D((cx, cy), -ang, 1.0)
            pts = np.c_[pts, np.ones(5)] @ R.T
            cv2.polylines(fr, [pts.astype(np.int32)], False, (26, 18, 22), max(2, int(eh * 0.16)), cv2.LINE_AA)


class Living:
    """One painting brought to life. frame(t) -> RGB uint8 array of the same size, t in seconds."""

    def __init__(self, img, people: bool = True, tremble: float = 0.0, seed: int = 7, lights: bool = True,
                 birds: bool = False, parallax: float = 1.0):
        cv2 = _cv2()
        self.img = np.asarray(img.convert("RGB")).copy()
        self.rng = np.random.default_rng(seed)
        self.tremble = float(tremble)
        h, w = self.img.shape[:2]
        self.layers = []  # (bbox, fg roi, soft mask roi, pivot, phase)
        self.bg = self.img
        self.lms: list[np.ndarray] = []
        if people:
            try:
                mask = person_mask(self.img)
                if mask.mean() / 255 < 0.6:  # not the whole frame (a misread empty room)
                    hole = cv2.dilate(mask, np.ones((17, 17), np.uint8))
                    small = cv2.resize(self.img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
                    fill = cv2.inpaint(small, cv2.resize(hole, (w // 2, h // 2)), 7, cv2.INPAINT_TELEA)
                    fill = cv2.resize(fill, (w, h), interpolation=cv2.INTER_CUBIC)
                    hm = (hole > 0)[..., None]
                    self.bg = np.where(hm, fill, self.img)
                    n, lab, st, _ = cv2.connectedComponentsWithStats((mask > 0).astype(np.uint8))
                    comps = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:3]
                    for k, i in enumerate(comps):
                        if st[i, cv2.CC_STAT_AREA] < h * w * 0.01:
                            continue
                        x, y, bw, bh = st[i, :4]
                        pad = int(max(bw, bh) * 0.04) + 8
                        x0, y0 = max(0, x - pad), max(0, y - pad)
                        x1, y1 = min(w, x + bw + pad), min(h, y + bh + pad)
                        cm = (lab[y0:y1, x0:x1] == i).astype(np.float32)
                        cm = cv2.GaussianBlur(cm, (0, 0), 1.6)
                        pivot = (float(x + bw / 2 - x0), float(y + bh - y0))
                        self.layers.append(((x0, y0, x1, y1), self.img[y0:y1, x0:x1].copy(), cm, pivot, k * 1.7))
            except Exception as e:  # noqa: BLE001
                print("  animate: no cut-out:", str(e)[:120], flush=True)
            try:
                self.lms = faces(self.img)
            except Exception as e:  # noqa: BLE001
                print("  animate: no faces:", str(e)[:120], flush=True)
        self.flames = []
        if lights:  # only where the picture shows a lamp: a sunset sky or a bright wall must not flicker (owner, 23 Dec)
            try:
                self.flames = flames(self.img)
            except Exception:  # noqa: BLE001
                self.flames = []
        self.blinks = []
        for _ in self.lms:  # every 2.4-4.4 s, a little out of step per face
            t, b = float(self.rng.uniform(0.3, 1.8)), []
            while t < 120:
                b.append(t)
                t += float(self.rng.uniform(2.4, 4.4))
            self.blinks.append(np.array(b))
        # outdoor daylight or dusk skies: a few distant crows crossing slowly, flapping, high in the frame. Things move
        # only where they would in life (owner, 23 Dec: no flicker in the open air; moving things instead)
        self.birds = []
        if birds:
            for g in range(2):  # two loose flocks, a few seconds apart
                t0, y, d = g * 6.5 + float(self.rng.uniform(0, 2)), float(self.rng.uniform(0.06, 0.22)) * h, 1 if g % 2 == 0 else -1
                for b in range(int(self.rng.integers(2, 5))):
                    self.birds.append((t0 + b * 0.35, y + float(self.rng.normal(0, h * 0.02)), d,
                                       float(self.rng.uniform(0.8, 1.2)) * h * 0.009, float(self.rng.uniform(0, 6))))
        self.depth = None
        if parallax > 0:
            try:
                d = depth_map(self.img)
                if float(d.std()) > 0.08:  # a flat picture (a close-up on a wall, a letter) gains nothing
                    self.depth = d - float(np.median(d))  # the middle distance stays put, near and far move apart
                    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
                    self.grid = (xx, yy)
                    self.amp = parallax * w * 0.011
                    self.phase = float(self.rng.uniform(0, 6.28))
            except Exception as e:  # noqa: BLE001
                print("  animate: no depth:", str(e)[:120], flush=True)
        self.dust = self.rng.uniform([0, 0], [w, h], (46, 2))
        self.dvel = self.rng.normal(0, 7, (46, 2)) + [4, -5]
        self.still = not (self.layers or self.lms or self.flames or self.tremble or self.birds
                          or self.depth is not None)

    def frame(self, t: float) -> np.ndarray:
        cv2 = _cv2()
        h, w = self.img.shape[:2]
        fr = self.bg.copy() if self.layers else self.img.copy()
        for t0, y, d, sz, ph in self.birds:  # drawn first, so a person in front hides them
            span = 11.0  # seconds to cross the frame, then the flock comes round again
            u = ((t - t0) % (span * 2.2)) / span
            if 0 <= u <= 1:
                x = (u if d > 0 else 1 - u) * (w + 8 * sz) - 4 * sz
                yy = y + sz * 0.8 * math.sin(t * 1.3 + ph)  # a slight rise and fall in flight
                f = math.sin(t * 9 + ph)  # wingbeat
                tip = sz * (0.2 + 0.9 * f)
                pts = np.array([[x - 2.2 * sz, yy - tip], [x - 0.9 * sz, yy - tip * 0.35], [x, yy + 0.3 * sz],
                                [x + 0.9 * sz, yy - tip * 0.35], [x + 2.2 * sz, yy - tip]], np.int32)
                xi, yi = int(min(max(x, 0), w - 1)), int(min(max(yy, 0), h - 1))
                lum = float(self.img[max(0, yi - 20):yi + 20, max(0, xi - 20):xi + 20].mean())
                col = (232, 230, 222) if lum < 115 else (28, 26, 32)  # white egrets under storm cloud, crows in light
                cv2.polylines(fr, [pts], False, col, max(2, int(sz * 0.45)), cv2.LINE_AA)
        offsets = []
        for (x0, y0, x1, y1), fg, cm, pv, ph in self.layers:
            s = 1 + 0.006 * math.sin(2 * math.pi * t / 3.6 + ph)  # breathing: a slight stretch from the base
            ang = 0.3 * math.sin(2 * math.pi * t / 5.3 + ph)  # and a fraction of a degree of sway
            M = cv2.getRotationMatrix2D(pv, ang, 1.0)
            M[1, 1] *= s
            M[1, 2] += pv[1] * (1 - s)
            g = cv2.warpAffine(fg, M, (x1 - x0, y1 - y0), borderMode=cv2.BORDER_REFLECT)
            m = cv2.warpAffine(cm, M, (x1 - x0, y1 - y0))[..., None]
            roi = fr[y0:y1, x0:x1].astype(np.float32)
            fr[y0:y1, x0:x1] = (roi * (1 - m) + g * m).astype(np.uint8)
            offsets.append(((x0, y0, x1, y1), M))
        if not self.tremble:
            for lm, bl in zip(self.lms, self.blinks):
                d = np.abs(bl - t).min() if len(bl) else 9
                amt = max(0.0, 1 - d / 0.09) * 1.3
                if amt > 0.02:
                    for (x0, y0, x1, y1), M in offsets:  # the eyes move with the breathing body they sit on
                        c = lm.mean(0)
                        if x0 <= c[0] < x1 and y0 <= c[1] < y1:
                            lm = (np.c_[lm - [x0, y0], np.ones(len(lm))] @ M.T) + [x0, y0]
                            break
                    blink(fr, lm.astype(np.float32), min(1.0, amt))
        for k, (cx, cy) in enumerate(self.flames):  # a warm glow breathing around each flame
            g = 1 + 0.045 * math.sin(t * 7.3 + k * 2.1) + 0.025 * math.sin(t * 12.9 + k)  # a slow, soft lamp breath
            r = int(h * 0.16)
            y0, y1, x0, x1 = max(0, int(cy) - r), min(h, int(cy) + r), max(0, int(cx) - r), min(w, int(cx) + r)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            fall = (np.clip(1 - np.hypot(yy - cy, xx - cx) / r, 0, 1) ** 1.5)[..., None].astype(np.float32)
            sub = fr[y0:y1, x0:x1].astype(np.float32)
            fr[y0:y1, x0:x1] = np.clip(sub * (1 + (g - 1) * fall * 1.6), 0, 255).astype(np.uint8)
        if self.depth is not None:  # a slow figure-of-eight camera drift: near things move more than far ones
            ox = self.amp * math.sin(2 * math.pi * t / 9.0 + self.phase)
            oy = self.amp * 0.35 * math.sin(2 * math.pi * t / 13.0 + self.phase)
            xx, yy = self.grid
            fr = cv2.remap(fr, xx - self.depth * ox, yy - self.depth * oy, cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_REFLECT)
        if self.tremble:
            dx, dy = (self.rng.normal(0, self.tremble, 2)).tolist()
            fr = cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), borderMode=cv2.BORDER_REFLECT)
        p = (self.dust + self.dvel * t) % [w, h]  # dust motes drifting in the air
        ov = fr.copy()
        for j, (x, y) in enumerate(p):
            cv2.circle(ov, (int(x), int(y)), 2 + j % 3, (235, 225, 205), -1, cv2.LINE_AA)
        return cv2.addWeighted(ov, 0.14, fr, 0.86, 0)
