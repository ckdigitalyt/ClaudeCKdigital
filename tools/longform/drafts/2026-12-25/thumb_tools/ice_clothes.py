"""Ice thumbnail: the clothed people (edited paintings t14, t15) set into the finished colour thumbnail.
usage: ice_clothes.py PICTURE_DIR COLOUR_THUMB OUT"""
import sys

import cv2
import numpy as np

D, base, out = sys.argv[1:4]
b = cv2.imread(base)
H, W = b.shape[:2]
# name: picture, how far its head moved from the first painting, outline in that picture's own pixels
P = {
    "old": ("t15", (-7, -11), [(268, 175), (285, 120), (360, 95), (440, 105), (470, 170), (452, 230), (450, 290), (500, 330), (540, 400), (585, 520), (592, 582),
                               (250, 590), (160, 620), (150, 740), (150, 896), (50, 896), (20, 700), (25, 540), (80, 450), (130, 330), (180, 280), (290, 250)]),
    "man": ("t14", (8, -13), [(1105, 200), (1110, 130), (1200, 85), (1310, 105), (1370, 180), (1365, 290), (1420, 330), (1500, 440), (1545, 590), (1545, 760),
                              (1570, 840), (1550, 896), (1500, 896), (1495, 650), (1480, 610), (1250, 582), (1020, 570), (1018, 548), (975, 535), (990, 490), (1030, 370), (1130, 310)]),
    "boy": ("t15", (-3, -7), [(690, 330), (690, 200), (780, 175), (890, 210), (900, 330), (880, 390), (940, 410), (990, 510), (995, 575), (895, 595), (670, 595), (585, 575), (590, 510), (640, 420), (700, 390)]),
}
# the first, bare-chested figures are taken out of the background before the dressed ones go in
old = np.zeros((H, W), np.uint8)
for q in ([(225, 290), (150, 300), (100, 400), (60, 530), (50, 720), (130, 720), (200, 500), (470, 490), (440, 400), (420, 300), (372, 270)],
          [(585, 338), (520, 348), (478, 420), (448, 495), (785, 495), (775, 420), (750, 352), (690, 335)],
          [(890, 310), (835, 330), (795, 440), (780, 490), (1130, 490), (1180, 560), (1190, 720), (1250, 720), (1225, 520), (1190, 400), (1140, 330), (1060, 300)]):
    cv2.fillPoly(old, [np.int32(q)], 255)
old = cv2.dilate(old, np.ones((13, 13), np.uint8))
old[484:, 118:1195] = 0
c = cv2.inpaint(b, old, 4, cv2.INPAINT_TELEA)
grain = np.random.default_rng(2).normal(0, 2.5, (H, W, 1)) * (old[..., None] > 0)
res = c.astype(np.float32) + cv2.GaussianBlur(grain.astype(np.float32), (0, 0), .7)[..., None]
yy = np.arange(H, dtype=np.float32)
shade = 1 - .30 * np.clip((yy - 230) / 170, 0, 1)   # a darker river, so that the pale clothes stand out
shade = np.repeat(shade[:, None], W, 1)
shade[505:, 118:1192] = 1
res *= cv2.GaussianBlur(shade, (0, 0), 3)[..., None]
people = np.zeros((H, W), np.float32)  # saved beside OUT, for ice_depth.py
for name, (pic, (dx, dy), poly) in P.items():
    a = cv2.imread(f"{D}/{pic}.jpg")
    if name == "boy":   # no shirt pocket in 1833: plain cloth from beside it
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.int32([(803, 518), (893, 518), (893, 545), (850, 553), (803, 555)])], 255)
        a = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
    if name == "man":   # no buttons either, tied at the waist only
        m = np.zeros(a.shape[:2], np.uint8)
        for c, r in (((1212, 437), 9), ((1226, 465), 13)):
            cv2.circle(m, c, r, 255, -1)
        a = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
    pm = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(pm, [np.int32(poly)], 1)
    g = np.where(pm > 0, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
    core = cv2.erode(pm, np.ones((45, 45), np.uint8))
    g[core > 0] = cv2.GC_FGD
    cv2.grabCut(a, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    m = ((g == 1) | (g == 3)).astype(np.uint8)
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.float32)
    M = np.float32([[.8, 0, -.8 * dx], [0, .8, 44 - .8 * dy]])
    w = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA).astype(np.float32)
    m = cv2.GaussianBlur(cv2.warpAffine(m, M, (W, H)), (0, 0), 1.1)
    if name == "boy":   # his first, wide-eyed face
        f = np.zeros((H, W), np.float32)
        cv2.ellipse(f, (636, 338), (62, 62), 0, 0, 360, 1, -1)
        f = cv2.GaussianBlur(f, (0, 0), 9)[..., None]
        w = w * (1 - f) + b.astype(np.float32) * f
    res = res * (1 - m[..., None]) + w * m[..., None]
    people = np.maximum(people, m)
# the labels stay on top
for x, y, X, Y in ((30, 604, 404, 716), (415, 606, 780, 716)):
    res[y:Y, x:X] = b[y:Y, x:X]
yel = ((b[..., 2] > 215) & (b[..., 1] > 165) & (b[..., 0] < 70)).astype(np.uint8)
yel[116:] = 0
k = cv2.GaussianBlur(cv2.dilate(yel, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))).astype(np.float32), (0, 0), 1)[..., None]
res = res * (1 - k) + b * k
cv2.imwrite(out, np.clip(res, 0, 255).astype(np.uint8), [1, 96])
cv2.imwrite(out + ".people.png", (people * 255).astype(np.uint8))
