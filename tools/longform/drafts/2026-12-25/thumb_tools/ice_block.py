"""Put the video's ice block (thumbnail picture t1) in front of the crowd picture (s01). usage: ice_block.py PICTURE_DIR OUT.jpg"""
import sys

import cv2
import numpy as np

D, OUT = sys.argv[1:3]
b, a = cv2.imread(f"{D}/t1.jpg"), cv2.imread(f"{D}/s01.jpg").astype(np.float32)
# the block's outline, by hand, in pixels of the picture shown 916 wide, cut off below (the frame hides the rest)
k = b.shape[1] / 916
P = np.array([(614, 90), (618, 84), (742, 52), (750, 52), (830, 85), (833, 92), (833, 330), (614, 330)], np.float32)
x0, y0, x1, y1 = 611, 49, 836, 330
m = np.zeros(b.shape[:2], np.uint8)
cv2.fillPoly(m, [(P * k).astype(np.int32)], 255)
X0, Y0, X1, Y1 = (int(v * k) for v in (x0, y0, x1, y1))
i, m = b[Y0:Y1, X0:X1], m[Y0:Y1, X0:X1]
nw = 400
nh = int(i.shape[0] * nw / i.shape[1])
i = cv2.resize(i, (nw, nh), interpolation=cv2.INTER_AREA).astype(np.float32)
m = cv2.GaussianBlur(cv2.resize(m, (nw, nh)), (0, 0), 1.6).astype(np.float32)[..., None] / 255
i = np.clip((i - 170) * 1.25 + 165, 0, 255) * np.array([1.06, .97, .74], np.float32)                                             # colder
yy, xx = np.mgrid[0:nh, 0:nw].astype(np.float32)
i *= (1.08 - .30 * (yy / nh) ** 1.5)[..., None]              # darker towards the ground
i = i * (1 - .16) + np.array([90, 170, 225], np.float32) * .16 * (1.1 - yy / nh)[..., None]   # golden daylight on top
X, Y = 552, 985 - nh                                         # it stands below the lower edge of the frame
g = np.zeros(a.shape[:2], np.float32)
cv2.rectangle(g, (X - 10, Y + 130), (X + nw + 10, 1023), 1, -1)
a *= 1 - .45 * cv2.GaussianBlur(g, (0, 0), 14)[..., None]    # shadow round it
a += cv2.GaussianBlur(g, (0, 0), 55)[..., None] * np.array([40, 24, 0], np.float32)   # its cold light
e = min(nh, a.shape[0] - Y)
a[Y:Y + e, X:X + nw] = a[Y:Y + e, X:X + nw] * (1 - m[:e]) + i[:e] * m[:e]
cv2.imwrite(OUT, np.clip(a, 0, 255).astype(np.uint8), [1, 95])
