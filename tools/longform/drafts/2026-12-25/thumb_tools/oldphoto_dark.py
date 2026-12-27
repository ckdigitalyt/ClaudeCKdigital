"""Bright colour painting -> muted, darker old photograph (first-train thumbnail, 27 Dec 2026).
The hits of the "N years ago" field are darker (lightness 42) and have little strong colour (10% of the picture).
usage: oldphoto_dark.py IN.jpg OUT.jpg [fade .5] [gamma 1.5] [brown 1.0] [LIFT ellipses x,y,rx,ry;... in 1280x720]"""
import sys

import cv2
import numpy as np

a = cv2.resize(cv2.imread(sys.argv[1]), (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
fade, gamma, brown = (float(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((3, .5), (4, 1.5), (5, 1.0)))
L, A, B = cv2.split(cv2.cvtColor(a, cv2.COLOR_BGR2LAB))
n = L / 100
L2 = 100 * n ** gamma
L2 = np.where(L2 > 62, 62 + (L2 - 62) * .62, L2)                       # no burnt-out white sky
sky = np.clip((L - 72) / 18, 0, 1)
A, B = A * fade * (1 - .55 * sky), B * fade * (1 - .7 * sky)           # sky stays neutral, never yellow
green = np.clip(-A / 10, 0, 1)
A = A * (1 - .45 * green) + brown * 1.6 * (1 - sky)                    # grass goes olive, shadows softly brown
B = B + brown * 3.2 * (1 - .75 * sky)
lift = np.zeros((720, 1280), np.float32)                                # the people and the engine stay clear
for e in (sys.argv[6].split(";") if len(sys.argv) > 6 else []):
    x, y, rx, ry = map(int, e.split(","))
    cv2.ellipse(lift, (x, y), (rx, ry), 0, 0, 360, 1, -1)
lift = cv2.GaussianBlur(lift, (0, 0), 40) * (1 - sky)
L2 = L2 + lift * np.maximum(L - L2, 0) * .95 + lift * 5 * (L2 < 45)
A, B = A * (1 + .3 * lift), B * (1 + .3 * lift)
c = cv2.GaussianBlur(L2, (0, 0), 24)
L2 = c + (L2 - c) * 1.22                                               # local contrast keeps the engine and faces crisp
yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
v = ((xx / 1280 - .55) ** 2 + (yy / 720 - .5) ** 2) / .5
L2 = L2 * (1 - .32 * v ** 1.3) + np.random.default_rng(3).normal(0, 1.6, L.shape).astype(np.float32)
o = cv2.cvtColor(cv2.merge([np.clip(L2, 0, 100), A, B]).astype(np.float32), cv2.COLOR_LAB2BGR)
cv2.imwrite(sys.argv[2], np.clip(o * 255, 0, 255).astype(np.uint8), [1, 96])
