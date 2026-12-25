"""Ice thumbnail in old-photo sepia; only the ice and the words keep their colour. No new picture is painted.
usage: ice_tone.py thumb_a_colour.jpg thumb_a.jpg"""
import sys
import cv2
import numpy as np

a = cv2.imread(sys.argv[1]).astype(np.float32)[..., ::-1]
r, g, b = a[..., 0], a[..., 1], a[..., 2]
H, W = g.shape
y, x = np.mgrid[0:H, 0:W]
blur = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
# words: the yellow letters with their black outline, and the two labels
yellow = ((r > 215) & (g > 165) & (b < 70) & (y < 112)).astype(np.uint8)
words = cv2.dilate(yellow, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
words[608:714, 34:400] = 1
words[608:714, 419:777] = 1
words = blur(words, 1.0)
# ice: the block itself, by shape and by its blue
box = np.zeros((H, W), np.uint8)
cv2.fillPoly(box, [np.int32([(135, 535), (200, 516), (420, 510), (960, 512), (1150, 520), (1190, 545), (1195, 719), (112, 719), (118, 550)])], 1)
cold = (b > r - 6).astype(np.uint8)
cold = cv2.morphologyEx(cv2.morphologyEx(cold, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
ice = blur(box * cold, 3)
t = a @ np.float32([.35, .5, .15])
t = np.clip((t - t.mean()) * 1.18 + t.mean(), 0, 255) / 255
t = t + .30 * t * (1 - t) ** 2 * 2  # lift the dark faces
s = np.stack([t ** .74 * 255, t ** 1.02 * 206, t ** 1.42 * 134], -1)  # warm brown, not grey (owner, 25 Dec)
s += np.random.default_rng(1).normal(0, 4.5, t.shape)[..., None]
s *= (1 - .42 * np.clip(((x - 640) / 760) ** 2 + ((y - 330) / 450) ** 2 - .5, 0, 1))[..., None]
keep = np.maximum(words, ice)[..., None]
o = s * (1 - keep) + a * keep
cv2.imwrite(sys.argv[2], np.clip(o, 0, 255).astype(np.uint8)[..., ::-1], [1, 96])
