import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools" / "longform"))
import release  # noqa: E402


def test_release_time_zone_is_respected():
    six_pm = release.parse_at("2026-12-30T18:00:00")
    assert six_pm.isoformat() == "2026-12-30T18:00:00+05:30"
    assert release.parse_at("2026-12-30T12:30:00Z") == six_pm
    assert release.parse_at("2026-12-30T18:00:00+05:30") == six_pm
