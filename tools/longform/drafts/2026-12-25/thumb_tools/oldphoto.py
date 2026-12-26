"""Colour picture -> realistic old photograph: real colours, faded; whites and sky neutral, never yellow (owner, 26 Dec 2026).
usage: oldphoto.py IN.jpg OUT.jpg [fade .62] [KEEP polygons as JSON in 1280x720, colours kept there]"""
import json
import sys

import cv2
import numpy as np

a = cv2.resize(cv2.imread(sys.argv[1]), (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
fade = float(sys.argv[3]) if len(sys.argv) > 3 else .62
L, A, B = cv2.split(cv2.cvtColor(a, cv2.COLOR_BGR2LAB))
keep = np.zeros((720, 1280), np.float32)
for p in json.loads(sys.argv[4]) if len(sys.argv) > 4 else []:
    cv2.fillPoly(keep, [np.int32(p)], 1)
keep = cv2.GaussianBlur(keep, (0, 0), 14)
light = np.clip((L - 60) / 35, 0, 1) * np.clip(1 - np.hypot(A, B) / 32, 0, 1)      # sky, water, white cloth
sat = fade + (1 - fade) * keep
A, B = A * sat * (1 - .5 * light), B * sat * (1 - .6 * light)
dark = (1 - np.clip(L / 100, 0, 1)) * (1 - keep)
A, B = A + 1.6 * dark, B + 3 * dark
green = np.clip(-A / 12, 0, 1) * (1 - keep)
A = A * (1 - .4 * green)
yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
v = ((xx / 1280 - .55) ** 2 + (yy / 720 - .5) ** 2) / .5
L = (50 + (L - 50) * 1.05 + 2) * (1 - .2 * v ** 1.5) + np.random.default_rng(3).normal(0, 1.4, L.shape).astype(np.float32)
o = cv2.cvtColor(cv2.merge([np.clip(L, 0, 100), A, B]).astype(np.float32), cv2.COLOR_LAB2BGR)
cv2.imwrite(sys.argv[2], np.clip(o * 255, 0, 255).astype(np.uint8), [1, 96])
