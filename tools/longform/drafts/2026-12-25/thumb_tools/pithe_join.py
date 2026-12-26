"""Join the ghost of t7 (biting a real rolled pithe) with the family of t8; earrings off. usage: pithe_join.py PICTURE_DIR OUT.jpg"""
import sys

import cv2
import numpy as np

D, OUT = sys.argv[1:3]
a, b = cv2.imread(f"{D}/t7.jpg"), cv2.imread(f"{D}/t8.jpg")
k = a.shape[1] / 960
v = lambda x: int(x * k)
m = np.zeros(b.shape[:2], np.uint8)
for x, y in ((601, 207), (680, 207)):                       # a widow wears no earrings
    cv2.circle(m, (v(x), v(y)), v(5), 255, -1)
b = cv2.inpaint(b, m, 4, cv2.INPAINT_TELEA)
s = np.zeros(b.shape[:2], np.float32)
cv2.fillPoly(s, [(np.array([(485, -20), (485, 250), (551, 262), (551, 408), (484, 420), (484, 560), (980, 560), (980, -20)]) * k).astype(np.int32)], 1)
s = cv2.GaussianBlur(s, (0, 0), 3)[..., None]
o = a * (1 - s) + b * s
# the window between the two pictures becomes plain wall: each row runs smoothly from the wall on its left to the wall on its right
x0, x1, y1 = v(474), v(564), v(268)
l = cv2.GaussianBlur(np.median(a[:y1 + 60, x0 - 14:x0], axis=1).astype(np.float32), (1, 85), 0)
r = cv2.GaussianBlur(np.median(b[:y1 + 60, x1:x1 + 14], axis=1).astype(np.float32), (1, 85), 0)
q = np.linspace(0, 1, x1 - x0)[None, :, None]
wall = l[:, None] * (1 - q) + r[:, None] * q
wall += cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, wall.shape[:2]), (0, 0), 9)[..., None] * 40
u = np.zeros(b.shape[:2], np.float32)
u[:y1, x0:x1] = 1
u = cv2.GaussianBlur(u, (0, 0), 6)[:y1 + 60, x0:x1, None]
o[:y1 + 60, x0:x1] = o[:y1 + 60, x0:x1] * (1 - u) + wall * u
cv2.imwrite(OUT, np.clip(o, 0, 255).astype(np.uint8), [1, 95])
