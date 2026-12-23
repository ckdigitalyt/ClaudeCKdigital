import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/short"))
import animate  # noqa: E402


def test_still_room_gets_flame_and_dust_but_keeps_size():
    a = np.full((360, 640, 3), 30, np.uint8)
    a[150:160, 300:308] = (255, 200, 60)  # a lantern flame
    lv = animate.Living(Image.fromarray(a), people=False)
    assert lv.flames and not lv.layers and not lv.lms
    f0, f1 = lv.frame(0.0), lv.frame(0.37)
    assert f0.shape == a.shape and f0.dtype == np.uint8
    assert np.abs(f0.astype(int) - f1.astype(int)).sum() > 0  # it moves


def test_blink_only_touches_the_eye_region():
    fr = np.full((200, 200, 3), 120, np.uint8)
    lm = np.full((478, 2), 100.0, np.float32)
    lm[33], lm[133], lm[159], lm[145] = (60, 80), (90, 80), (60, 76), (60, 84)
    lm[362], lm[263], lm[386], lm[374] = (110, 80), (140, 80), (125, 76), (125, 84)
    fr[75:86, 60:90] = 255
    before = fr.copy()
    animate.blink(fr, lm, 1.0)
    assert (fr[0:40] == before[0:40]).all() and (fr[78:82, 65:85] != 255).any()
