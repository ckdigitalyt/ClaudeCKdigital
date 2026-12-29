import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools" / "longform"))
import release  # noqa: E402


def test_release_time_zone_is_respected():
    six_pm = release.parse_at("2026-12-30T18:00:00")
    assert six_pm.isoformat() == "2026-12-30T18:00:00+05:30"
    assert release.parse_at("2026-12-30T12:30:00Z") == six_pm
    assert release.parse_at("2026-12-30T18:00:00+05:30") == six_pm


def test_a_moved_schedule_is_read_back_until_it_matches(monkeypatch):
    monkeypatch.setattr(release.time, "sleep", lambda s: None)
    old, new = "2026-12-30T07:00:00Z", "2026-12-30T12:30:00Z"
    reads = [old, old, old, new]  # current state, then two stale read-backs, then the new time

    class Call:
        def __init__(self, r):
            self.r = r

        def execute(self):
            return self.r

    class YT:
        def videos(self):
            return self

        def list(self, **k):
            return Call({"items": [{"status": {"privacyStatus": "private", "publishAt": reads.pop(0) if reads else new}}]})

        def update(self, **k):
            assert k["body"]["status"]["publishAt"] == new
            return Call({})

    line = release.set_status(YT(), "x", release.parse_at("2026-12-30T18:00:00"))
    assert line == f"x: private, publishAt={new}"
