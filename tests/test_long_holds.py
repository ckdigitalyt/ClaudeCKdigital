"""One picture on screen for 9-11 s was the owner's complaint on two videos (25 Dec 2026): zooms do not count."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
import framing  # noqa: E402


def ep(*shots):
    return {"scenes": [{"narration_bn": "ক" * 95, "gap": 0.8, "shots": list(shots)}]}


def test_long_hold_is_named_and_a_second_picture_clears_it():
    assert framing.long_holds(ep({"id": "a"})) == [("a", 9.1)]
    assert framing.long_holds(ep({"id": "a"}, {"id": "b", "reuse": "a"})) == [("a", 9.1)]  # same picture again
    assert framing.long_holds(ep({"id": "a"}, {"id": "b"})) == []
