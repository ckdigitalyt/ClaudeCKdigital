"""Porters picture as a realistic old photograph: no yellow cast, faded natural colours, soft brown shadows. usage: ice_oldphoto.py t45.jpg OUT_DIR"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
SRC, O = Path(sys.argv[1]), Path(sys.argv[2])
im = cv2.imread(str(SRC)).astype(np.float32) / 255
H, W = im.shape[:2]
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
ice = np.zeros((H, W), np.float32)
cv2.fillPoly(ice, [(np.array([(300, 308), (506, 308), (506, 418), (300, 418)]) * W / 800).astype(np.int32)], 1)
ice = cv2.GaussianBlur(ice, (0, 0), 5)
sky = lab[: int(.35 * H), : int(.3 * W)].reshape(-1, 3)
cast = np.median(sky, 0)[1:]                       # the yellow of the sky


def grade(name, take, sat, warm):
    L, a, b = [lab[..., i].copy() for i in range(3)]
    t = np.clip(L / 90, 0, 1) ** 1.3               # the cast is strongest in the light parts
    a -= cast[0] * take * t
    b -= cast[1] * take * t
    a *= sat
    b *= sat
    k = 1 - np.clip(L / 100, 0, 1)
    a += warm * (.35 + .5 * k)                     # a little brown, more in the shadows, as in an aged print
    b += warm * (1.0 + .9 * k)
    keep = ice                                     # the ice stays cold blue
    a = a * (1 - keep) + (lab[..., 1] * .85) * keep
    b = b * (1 - keep) + (lab[..., 2] * .95 - 4) * keep
    L = 50 + (L - 50) * 1.06 - 2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2) / .5
    L = L * (1 - .22 * v ** 1.5) + np.random.default_rng(3).normal(0, 1.3, L.shape).astype(np.float32)
    o = cv2.cvtColor(np.dstack([np.clip(L, 0, 100), a, b]).astype(np.float32), cv2.COLOR_LAB2BGR)
    cv2.imwrite(str(O / f"{name}.jpg"), np.clip(o * 255, 0, 255).astype(np.uint8), [1, 95])


O.mkdir(parents=True, exist_ok=True)
grade("natural", .95, .72, 3.0)
grade("brown", .80, .55, 7.0)
