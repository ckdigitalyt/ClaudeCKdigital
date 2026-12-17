import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/longform"))
import build_episode  # noqa: E402


def test_reused_shot_points_at_earlier_picture(tmp_path):
    ep = {"img_dir": "tools/longform/x", "title": "t", "scenes": [
        {"id": 0, "mood": "hush", "shots": [{"id": "s01", "p": "a"}, {"id": "s02", "reuse": "s01", "zoom": 1.4}]}]}
    phrases = [{"t0": 0.0, "t1": 2.0, "text": "ক"}]
    scenes = [{"id": 0, "t0": 0.0, "speech_end": 2.0, "t1": 2.5}]
    spec, _ = build_episode.plan(ep, phrases, scenes, 2.5, tmp_path)
    s02 = spec["shots"][1]
    assert s02["img"] == "tools/longform/x/s01.jpg" and "reuse" not in s02
    assert s02["zoom"] == [1.4, 1.48]
    assert spec["caption_style"] == "none"
