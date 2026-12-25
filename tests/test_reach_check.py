import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "tools/longform"))
from reach_check import daily  # noqa: E402


def test_daily_adds_impressions_and_clicks_per_day():
    r = [{"video_id": "a", "date": "20261223", "video_thumbnail_impressions": "100", "video_thumbnail_impressions_ctr": "0.05"},
         {"video_id": "a", "date": "20261223", "video_thumbnail_impressions": "300", "video_thumbnail_impressions_ctr": "0.01"},
         {"video_id": "b", "date": "20261223", "video_thumbnail_impressions": "9", "video_thumbnail_impressions_ctr": "0"}]
    n, c = daily(r, ["a"])["a"]["20261223"]
    assert n == 400 and abs(c - 8) < 1e-6
