import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
import release  # noqa: E402

IST = release.IST


def test_default_short_two_hours_after_and_extras_on_slots():
    t = dt.datetime(2026, 12, 22, 17, 0, tzinfo=IST)
    got = release.short_times(t, 3)
    assert got == [dt.datetime(2026, 12, 22, 19, 0, tzinfo=IST), dt.datetime(2026, 12, 23, 10, 0, tzinfo=IST),
                   dt.datetime(2026, 12, 24, 15, 30, tzinfo=IST)]


def test_shorts_at_moves_all_shorts_off_the_release_day():
    t = dt.datetime(2026, 12, 22, 19, 0, tzinfo=IST)
    sa = dt.datetime(2026, 12, 23, 18, 0, tzinfo=IST)
    got = release.short_times(t, 3, sa)
    assert got == [sa, sa + dt.timedelta(days=1), sa + dt.timedelta(days=2)]
    assert all(x.date() > t.date() for x in got)
