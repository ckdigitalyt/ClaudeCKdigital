"""Code-drawn films (tools/longform/film.py): timings, bells on the footfall, and the review gate."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/longform"))
import film  # noqa: E402
import preflight  # noqa: E402

EPS = [p for p in (ROOT / "tools/longform/episodes").glob("*.json") if json.loads(p.read_text()).get("film")]


def test_every_scene_has_a_drawn_shot():
    assert EPS
    for p in EPS:
        ep = json.loads(p.read_text())
        drawn = set(re.findall(r"^(\w+):\(t,d,G\)=>", (ROOT / ep["film"] / "new.js").read_text(), re.M))
        for s in ep["scenes"]:
            assert s["film"] in drawn or "k" in s, s["film"]
        assert "end" in drawn


def test_cues_follow_the_voice_without_holes():
    ep = {"scenes": [{"film": "a", "k": 0}, {"film": "b"}]}
    c = film.cues(ep, [{"t0": 0.0, "t1": 4.2}, {"t0": 4.2, "t1": 9.0}], 20.0)
    assert [x["id"] for x in c] == ["a", "b", "end"]
    assert all(a["s1"] == b["s0"] for a, b in zip(c, c[1:])) and c[-1]["s1"] == 20.0


def test_bells_start_on_a_footfall():
    out = film.on_step([{"kind": "jhun", "t": 5.0}, {"kind": "owl", "t": 5.0}])
    assert abs(out[0]["t"] / film.STEP - round(out[0]["t"] / film.STEP)) < 1e-6 and out[1]["t"] == 5.0


def test_changed_drawings_block_the_upload(tmp_path, monkeypatch):
    ep = json.loads(EPS[0].read_text())
    monkeypatch.setattr(preflight, "LF", tmp_path)
    (tmp_path / "reviewed").mkdir()
    assert preflight.check_pictures("x", ep, tmp_path)  # never reviewed
    (tmp_path / "reviewed/x.json").write_text(json.dumps({"film": film.film_sha(ep)}))
    assert preflight.check_pictures("x", ep, tmp_path) == []
    (tmp_path / "reviewed/x.json").write_text(json.dumps({"film": "old"}))
    assert preflight.check_pictures("x", ep, tmp_path)
