import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
from build_episode import quicken  # noqa: E402


def test_opening_shots_are_cut_short_later_ones_kept():
    shots = [{"id": "s01", "t0": 0.0, "zoom": [1, 1.08], "fade": True}, {"id": "s02", "t0": 12.0},
             {"id": "s03", "t0": 80.0}]
    out = quicken(shots, total=100.0)
    lens = [(out[i + 1]["t0"] if i + 1 < len(out) else 100.0) - x["t0"] for i, x in enumerate(out)]
    assert all(L <= 4.5 for x, L in zip(out, lens) if x["t0"] < 75)
    assert [x for x in out if x["id"] == "s03"] == [{"id": "s03", "t0": 80.0}]  # a shot after the opening is untouched
    assert out[0]["fade"] and not any(x.get("fade") for x in out[1:])
    assert len({tuple(x.get("zoom", [])) for x in out if x["id"] == "s01"}) == len([x for x in out if x["id"] == "s01"])
