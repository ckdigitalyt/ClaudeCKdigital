"""The picture budget: $10 a month in all, with one-date extras only where the owner said so."""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "longform"))
import images_cf as c

USED = {"2026-12-19": 21913, "2026-12-20": 37736, "2026-12-21": 29585, "2026-12-22": 8370, "2026-12-23": 38387,
        "2026-12-24": 52435, "2026-12-25": 31195}


def room(days, day):
    """How many neurons may still be used on `day`."""
    n = 0
    while c.allowed(days, day, n + 100):
        n += 100
    return n


def test_two_videos_fit_on_the_day_the_owner_approved_and_the_month_stays_under_ten_dollars():
    n = room(USED, dt.date(2026, 12, 25))
    assert n >= 19000  # about 100 pictures
    over = sum(max(0, v - c.FREE_PER_DAY) for v in USED.values()) + n
    assert 5 + over * 0.011 / 1000 <= 10


def test_no_month_can_pass_ten_dollars_even_at_the_daily_maximum():
    days, day = {}, dt.date(2027, 1, 19)
    while day < dt.date(2027, 2, 19):
        days[day.isoformat()] = room(days, day)
        day += dt.timedelta(days=1)
    over = sum(max(0, v - c.FREE_PER_DAY) for v in days.values())
    assert 9 < 5 + over * 0.011 / 1000 <= 10
    assert days["2027-02-18"] == c.FREE_PER_DAY  # once the money is used, the free allowance still works


def test_the_extra_is_for_that_date_only():
    days = dict(USED, **{"2026-12-25": 31195 + 19000})
    assert room(days, dt.date(2026, 12, 26)) == c.FREE_PER_DAY + c.CF_DAY_OVERAGE  # the normal day again


def test_builds_of_different_episodes_run_side_by_side():
    y = (Path(__file__).resolve().parents[1] / ".github/workflows/longform-daily.yml").read_text()
    assert "group: longform-daily-${{ github.event.inputs.episode || 'scheduled' }}" in y
