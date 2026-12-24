import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
from build_episode import open_sky  # noqa: E402


def test_birds_need_a_bright_open_sky(tmp_path):
    day = np.full((360, 640, 3), 200, np.uint8)
    day[200:] = 60
    night = np.full((360, 640, 3), 40, np.uint8)
    wall = np.random.default_rng(1).integers(0, 255, (360, 640, 3), np.uint8)
    for name, im, want in (("day", day, True), ("night", night, False), ("wall", wall, False)):
        cv2.imwrite(str(tmp_path / f"{name}.png"), im)
        assert open_sky(tmp_path / f"{name}.png") is want
    assert open_sky(tmp_path / "missing.png") is False
