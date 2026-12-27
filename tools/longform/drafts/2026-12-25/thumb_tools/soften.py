"""Lower contrast and saturation of toned thumbnail art, run after oldphoto_dark.py (first train, 27 Dec 2026).
usage: soften.py IN.jpg OUT.jpg [saturation .68] [strongest colour 28] [darkest 11] [lightest 90] [local contrast .82]"""
import sys

import cv2
import numpy as np

sat, cap, lo, hi, local = (float(sys.argv[i]) if len(sys.argv) > i else d
                           for i, d in enumerate((.68, 28, 11, 90, .82), 3))
L, A, B = cv2.split(cv2.cvtColor(cv2.imread(sys.argv[1]).astype(np.float32) / 255, cv2.COLOR_BGR2LAB))
base = cv2.bilateralFilter(L, 0, 14, 18)
x = base / 100
x = x + .16 * (1 - x) ** 4                                   # open the black shadows
L2 = lo + (hi - lo) * np.clip(x, 0, 1) + (L - base) * local
c = np.hypot(A, B) + 1e-3
s = c * sat
s = np.where(s > cap * .6, cap * .6 + cap * .4 * np.tanh((s - cap * .6) / (cap * .4)), s)
o = cv2.cvtColor(cv2.merge([np.clip(L2, 0, 100), A * s / c, B * s / c]).astype(np.float32), cv2.COLOR_LAB2BGR)
cv2.imwrite(sys.argv[2], np.clip(o * 255, 0, 255).astype(np.uint8), [1, 95])
