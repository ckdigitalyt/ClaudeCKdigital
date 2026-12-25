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


def test_story_events_follow_sounds_and_stay_rare():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
    import build_episode as b
    ev = b.story_events([{"kind": "knock", "t": 10.0}, {"kind": "knock", "t": 12.0}, {"kind": "thunder", "t": 30.0},
                         {"kind": "crickets", "t": 0.0, "bed": True, "dur": 60}, {"kind": "heartbeat", "t": 50.0}])
    assert [e["kind"] for e in ev] == ["jolt", "lightning", "pulse"]


def test_ghost_floats_only_when_alone():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
    import build_episode as b
    ep = {"voice_cast": {"GHOTON": "GHOST", "THAMMA": "ELDER_WOMAN"}, "series": "bhoot"}
    assert b.live_extras("ghost in a room", ep, {"chars": ["GHOTON"]})["ghost"]
    assert not b.live_extras("ghost and grandmother", ep, {"chars": ["GHOTON", "THAMMA"]})["ghost"]
    x = b.live_extras("a bamboo grove by a pond at night under the stars, outside", ep, {})
    assert x["water"] and x["wind"] and x["stars"] and x["fog"]
    assert not any(b.live_extras("inside a bedroom at night", ep, {})[k] for k in ("water", "wind", "stars", "fog"))
    doc = {"series": "sekal", "format": "documentary"}
    assert b.live_extras("a block of ice with cold mist rolling off it", doc, {})["fog"]
    assert not b.live_extras("a sunny street", doc, {})["fog"]


def test_new_loops_move_but_keep_size():
    a = np.full((360, 640, 3), 40, np.uint8)
    a[250:, :] = (40, 90, 170)  # water
    a[30, 100] = a[50, 300] = (255, 255, 255)  # stars
    lv = animate.Living(Image.fromarray(a), people=False, parallax=0, water=True, wind=True, stars=True, fog=True,
                        fireflies=True)
    f0, f1 = lv.frame(0.0), lv.frame(0.8)
    assert f0.shape == a.shape and np.abs(f0.astype(int) - f1.astype(int)).sum() > 0


def test_moving_light_changes_only_light():
    a = np.full((360, 640, 3), 60, np.uint8)
    a[150:160, 300:308] = (255, 200, 60)
    lv = animate.Living(Image.fromarray(a), people=False, parallax=0, sway=True, window=[0.1, 0.1, 0.15, 0.25],
                        dusk=True)
    assert lv.sway and lv.beam is not None and lv.dusk and not lv.still
    f0, f1 = lv.frame(0.0), lv.frame(1.3)
    assert f0.shape == a.shape and np.abs(f0.astype(int) - f1.astype(int)).sum() > 0
    assert lv.frame(14.0).mean() < lv.frame(0.0).mean()  # dusk darkens


def test_light_flags_from_description():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
    import build_episode as b
    ep = {"voice_cast": {}, "series": "bhoot"}
    x = b.live_extras("grandmother holding up a hurricane lantern inside a bedroom at night by the window", ep, {})
    assert x["sway"] and x["window"] == "auto"
    assert b.live_extras("a room", ep, {"light": {"window": [0.1, 0.1, 0.2, 0.2]}})["window"] == [0.1, 0.1, 0.2, 0.2]
    assert b.live_extras("a village lane at sunset, outside", ep, {})["dusk"]


def test_archive_pictures_are_framed_and_exist():
    import json
    from pathlib import Path
    from PIL import Image
    import archive_frame
    im = archive_frame.frame(Image.new("RGB", (800, 573), (200, 180, 150)), "কলকাতার বরফঘর")
    assert im.size == (1536, 1024)
    root = Path(__file__).resolve().parents[1]
    for f in (root / "tools/longform/episodes").glob("*.json"):
        ep = json.loads(f.read_text())
        for sh in (x for s in ep.get("scenes", []) for x in s.get("shots", [])):
            if sh.get("archive"):
                assert sh.get("reuse") and (root / sh["archive"]).exists(), (f.name, sh["id"])


def test_no_blinking_unless_asked():
    """Owner, 25 Dec 2026: the blinking eyes looked wrong."""
    a = np.full((360, 640, 3), 120, np.uint8)
    assert animate.Living(Image.fromarray(a), people=False).blinking is False
