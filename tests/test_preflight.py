import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "longform"))
import preflight  # noqa: E402

EP = {"scenes": [{"shots": [{"id": "s01"}, {"id": "s02", "reuse": "s01"}]}], "thumb_art": [{"id": "t1"}]}


def test_voice_must_be_elevenlabs(tmp_path):
    (tmp_path / "voiced.json").write_text(json.dumps({"tts_engine": "maya_cpu"}))
    assert preflight.check_voice(tmp_path)
    (tmp_path / "voiced.json").write_text(json.dumps({"tts_engine": "eleven"}))
    assert preflight.check_voice(tmp_path) == []


def test_pictures_must_match_the_review(tmp_path, monkeypatch):
    lf = tmp_path / "lf"
    (lf / "reviewed").mkdir(parents=True)
    monkeypatch.setattr(preflight, "LF", lf)
    img = tmp_path / "img"
    img.mkdir()
    (img / "s01.jpg").write_bytes(b"picture one")
    assert "never reviewed" in preflight.check_pictures("ep", EP, img)[0]
    (lf / "reviewed" / "ep.json").write_text(json.dumps({"s01": hashlib.sha1(b"picture one").hexdigest()}))
    assert preflight.check_pictures("ep", EP, img) == []  # reused shot and missing thumbnail art are fine
    (img / "s01.jpg").write_bytes(b"repainted")
    assert "changed since review" in preflight.check_pictures("ep", EP, img)[0]


def test_cards(tmp_path):
    spec = {"overlays": [{"style": "endcard"}], "card_t": [3, 6]}
    (tmp_path / "render.json").write_text(json.dumps(spec))
    assert preflight.check_cards({}, tmp_path) == []
    spec.update(card_t=None)
    (tmp_path / "render.json").write_text(json.dumps(spec))
    assert preflight.check_cards({}, tmp_path)
    assert preflight.check_cards({"no_title_card": True}, tmp_path) == []
    assert preflight.check_cards({"format": "documentary"}, tmp_path) == []
    (tmp_path / "render.json").write_text(json.dumps({"overlays": [], "card_t": [3, 6]}))
    assert preflight.check_cards({}, tmp_path) == ["cards: no end card"]


@pytest.mark.skipif(subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0, reason="no ffmpeg")
def test_video_checks(tmp_path):
    v = tmp_path / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=1280x720:d=2",
                    "-f", "lavfi", "-i", "sine=f=440:d=2", "-shortest", str(v)], check=True)
    fails = preflight.check_video({"format": "cartoon"}, tmp_path)
    assert any("1920x1080" in f for f in fails) and any("shorter" in f for f in fails)
    assert not any("audio" in f for f in fails)


def test_missing_pictures(tmp_path):
    import images_cf
    spec = {"scenes": [{"shots": [{"id": "s1", "p": "a pot"}, {"id": "s2", "p": "a new boat"}, {"id": "s3", "reuse": "s1"}]}],
            "thumb_art": [{"id": "t1", "p": "ice"}]}
    for i, txt in (("s1", "Scene: a pot. Style"), ("s2", "Scene: an old boat. Style")):
        (tmp_path / f"{i}.jpg").write_bytes(b"x")
        (tmp_path / f"{i}.txt").write_text(txt)
    assert images_cf.missing(spec, tmp_path) == ["s2", "t1"]


def test_object_pictures_get_no_people_rules(tmp_path):
    import images_cf as I
    spec = {"style": "oil painting, true-to-life Bengali faces and proportions, no text", "setting": "Bengal"}
    q = I.shot_prompt({"id": "a", "p": "a slab of ice on a sack, no people, no hands"}, spec, tmp_path)
    assert I.EMPTY in q and "sindoor" not in q and "faces" not in q and "Anatomy" not in q
    q = I.shot_prompt({"id": "b", "p": "one workman guiding a block, nobody else"}, spec, tmp_path)
    assert I.ANATOMY in q and "sindoor" in q and I.EMPTY not in q


def test_the_set_is_reviewed_side_by_side_and_again_after_any_change(tmp_path, monkeypatch):
    """Owner, 28 Dec 2026: each picnic picture had passed alone; together the lorry changed shape in every scene."""
    monkeypatch.setattr(preflight, "LF", tmp_path)
    (tmp_path / "reviewed").mkdir()
    rf = tmp_path / "reviewed" / "ep.json"
    assert preflight.check_set("ep", EP)
    seen = {"s01": "aaa"}
    seen["_set"] = {"sha": preflight.set_sha(EP, seen), "passed": list(preflight.SET_CHECKS)[1:]}
    rf.write_text(json.dumps(seen))
    assert "not passed: faces" in preflight.check_set("ep", EP)[0]
    seen["_set"]["passed"] = list(preflight.SET_CHECKS)
    rf.write_text(json.dumps(seen))
    assert preflight.check_set("ep", EP) == []
    seen["s01"] = "bbb"  # one picture repainted: the whole set is looked at again
    rf.write_text(json.dumps(seen))
    assert preflight.check_set("ep", EP)


def test_the_crop_is_looked_at_before_the_build_and_again_after_any_change(tmp_path, monkeypatch):
    """Groom's party, 1 Jan 2027: every painting had passed, and the film cut heads off in nine shots."""
    monkeypatch.setattr(preflight, "LF", tmp_path)
    (tmp_path / "reviewed").mkdir()
    rf = tmp_path / "reviewed" / "ep.json"
    ep = {"scenes": [{"shots": [{"id": "s01", "p": "a man", "cy": 0.1}]}]}
    assert "framing.py" in preflight.check_framing("ep", ep)[0]
    seen = {"s01": "aaa"}
    seen["_framing"] = {"sha": preflight.framing_sha(ep, seen), "passed": ["heads"]}
    rf.write_text(json.dumps(seen))
    assert "not passed: subject" in preflight.check_framing("ep", ep)[0]
    seen["_framing"]["passed"] = list(preflight.FRAMING_CHECKS)
    rf.write_text(json.dumps(seen))
    assert preflight.check_framing("ep", ep) == []
    ep["scenes"][0]["shots"][0]["cy"] = 0.5
    assert preflight.check_framing("ep", ep)
    ep["scenes"][0]["shots"][0]["cy"] = 0.1
    rf.write_text(json.dumps({**seen, "s01": "repainted"}))
    assert preflight.check_framing("ep", ep)
