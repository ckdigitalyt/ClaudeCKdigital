"""Kitchen thumbnail picture as a realistic old photograph (natural colours, faded; no yellow). usage: kitchen_oldphoto.py u1.jpg art_out.jpg"""
import sys

import cv2
import numpy as np

a = cv2.imread(sys.argv[1])
H, W = a.shape[:2]
k = W / 800


def cover(a, x, y, rx, ry, dx, dy):
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, (int(x * k), int(y * k)), (int(rx * k), int(ry * k)), 0, 0, 360, 255, -1)
    s = cv2.warpAffine(a, np.float32([[1, 0, -dx * k], [0, 1, -dy * k]]), (W, H))
    m = (cv2.GaussianBlur(m, (0, 0), 2) / 255.)[..., None]
    return (a * (1 - m) + s * m).astype(np.uint8)


a = cover(a, 548, 68, 5, 8, 9, 0)                      # the mark on the widow's forehead
a = cover(a, 657, 86, 24, 7, 4, -17)                   # a hill in the distance
a = a[int(12 * k):int(434 * k), int(50 * k):int(800 * k)]
a = cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
L, A, B = cv2.split(cv2.cvtColor(a, cv2.COLOR_BGR2LAB))
food = np.zeros((720, 1280), np.float32)
cv2.fillPoly(food, [np.int32([(130, 610), (330, 595), (700, 590), (900, 690), (880, 720), (140, 720)])], 1)
cv2.rectangle(food, (360, 455), (540, 610), 1, -1)
food = cv2.GaussianBlur(food, (0, 0), 14)
sat = .62 + .38 * food                                 # food and fire keep their colour
dark = 1 - np.clip(L / 100, 0, 1)
A = A * sat + 1.6 * dark * (1 - food)
B = (B - 1.5) * sat + 3.0 * dark * (1 - food)
green = np.clip(-A / 12, 0, 1) * (1 - food)            # the bright modern-looking field fades most
A, B = A * (1 - .5 * green), B * (1 - .35 * green)
yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
v = ((xx / 1280 - .55) ** 2 + (yy / 720 - .5) ** 2) / .5
L = 50 + (L - 50) * 1.04 + 5
L = L * (1 - .20 * v ** 1.5) + np.random.default_rng(3).normal(0, 1.4, L.shape).astype(np.float32)
o = cv2.cvtColor(cv2.merge([np.clip(L, 0, 100), A, B]).astype(np.float32), cv2.COLOR_LAB2BGR)
cv2.imwrite(sys.argv[2], np.clip(o * 255, 0, 255).astype(np.uint8), [1, 96])
