"""Owner, 31 Dec 2026: a six-toed foot passed review. Hands, feet and digits are now counted, or nothing is built."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "longform"))
import mark_reviewed  # noqa: E402
import preflight  # noqa: E402

EP = {"scenes": [{"shots": [{"id": "s1", "p": "the bare feet of an old woman in water"}, {"id": "s2", "p": "a brass pot on a table"}]}]}


@pytest.mark.parametrize("ok", ["-", "far", "h5", "h5,h4,f3/h5,h2", "f5,f5/-"])
def test_possible_counts(ok):
    assert mark_reviewed.bad_count(ok) is None


@pytest.mark.parametrize("bad", ["f6", "h5,h5,h3", "f5,f5,f5", "h5/f4,f6", "ok", ""])
def test_impossible_counts(bad):
    assert mark_reviewed.bad_count(bad)


def _files(tmp_path, monkeypatch, counts):
    img = tmp_path / "img"
    img.mkdir()
    (tmp_path / "reviewed").mkdir()
    seen = {}
    for i in ("s1", "s2"):
        (img / f"{i}.jpg").write_bytes(i.encode())
        seen[i] = hashlib.sha1(i.encode()).hexdigest()
    if counts:
        seen["_counts"] = {"s1": counts.replace("SHA", seen["s1"][:8])}
    (tmp_path / "reviewed" / "e.json").write_text(json.dumps(seen))
    monkeypatch.setattr(preflight, "LF", tmp_path)
    return preflight.check_pictures("e", EP, img)


def test_uncounted_people_picture_blocks_the_build(tmp_path, monkeypatch):
    assert "s1" in _files(tmp_path, monkeypatch, None)[0]


def test_count_of_an_older_picture_does_not_pass(tmp_path, monkeypatch):
    assert _files(tmp_path, monkeypatch, "00000000 f5")


def test_counted_picture_passes(tmp_path, monkeypatch):
    assert _files(tmp_path, monkeypatch, "SHA f5,f5") == []


def test_marking_people_without_a_count_is_refused(tmp_path, monkeypatch):
    (tmp_path / "episodes").mkdir()
    (tmp_path / "episodes" / "e.json").write_text(json.dumps(EP))
    monkeypatch.setattr(mark_reviewed, "LF", tmp_path)
    for args in (["s1"], ["s1=f6"]):
        monkeypatch.setattr(sys, "argv", ["x", "e", *args])
        with pytest.raises(SystemExit) as e:
            mark_reviewed.main()
        assert "s1" in str(e.value)
