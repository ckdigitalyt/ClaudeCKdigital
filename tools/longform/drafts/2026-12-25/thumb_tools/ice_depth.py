"""Ice thumbnail with depth: the sepia people stand out against a dark background (owner, 26 Dec: "too bland, background
and foreground same colour"). usage: ice_depth.py COLOUR SEPIA OUT DARK TINT   (DARK 0-1 background, TINT 0-1 own colour of people)"""
import sys

import cv2
import numpy as np

col, sep, out, dark, tint = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
c, s = (cv2.imread(f).astype(np.float32) for f in (col, sep))
m = cv2.imread(col + ".people.png", 0).astype(np.float32) / 255
H, W = m.shape
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
blur = lambda a, k: cv2.GaussianBlur(a.astype(np.float32), (0, 0), k)
yel = ((c[..., 2] > 215) & (c[..., 1] > 165) & (c[..., 0] < 70) & (y < 112)).astype(np.uint8)
words = cv2.dilate(yel, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
words[606:716, 32:402] = 1
words[606:716, 417:779] = 1
words = blur(words, 1)
box = np.zeros((H, W), np.uint8)
cv2.fillPoly(box, [np.int32([(135, 535), (200, 516), (420, 510), (960, 512), (1150, 520), (1190, 545), (1195, 719), (112, 719), (118, 550)])], 1)
ice = blur(box, 3)
# background: dark warm brown, a soft glow low behind the heads so that dark faces and turbans keep their edge
glow = np.exp(-(((x - 640) / 560) ** 2 + ((y - 330) / 190) ** 2))
back = s * (dark + .30 * glow)[..., None] * np.float32([.72, .88, 1])
# people: more light and contrast, a part of their own colours
p = s * (1 - tint) + c * tint
p = 128 + (p - 128) * 1.14 + 10
rim = np.clip(m - blur(m, 5), 0, 1) * 2   # a thin light edge
p = p + rim[..., None] * np.float32([40, 62, 80])
o = back * (1 - m[..., None]) + p * m[..., None]
cool = blur(box, 26) * (1 - ice)          # cold light of the ice on the people next to it
o += cool[..., None] * np.float32([34, 16, 0])
i = 128 + (c - 128) * 1.08
keep = ice[..., None]
o = o * (1 - keep) + i * keep
keep = words[..., None]
o = o * (1 - keep) + c * keep
cv2.imwrite(out, np.clip(o, 0, 255).astype(np.uint8), [1, 95])
