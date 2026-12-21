import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "longform"))
import daily  # noqa: E402


def _setup(tmp_path, monkeypatch, approved_text):
    (tmp_path / "episodes").mkdir()
    for n in ("a", "b"):
        (tmp_path / "episodes" / f"{n}.json").write_text("{}")
    (tmp_path / "queue.txt").write_text("a\nb\n")
    (tmp_path / "published.json").write_text(json.dumps({}))
    if approved_text is not None:
        (tmp_path / "approved.txt").write_text(approved_text)
    monkeypatch.setattr(daily, "LF", tmp_path)


def test_scheduled_build_skips_unreviewed(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, "# header\nb\n")
    assert daily.next_episode() == "a"
    assert daily.next_episode(approved_only=True) is None  # never jumps the queue to b


def test_scheduled_build_takes_reviewed(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, "# header\na\n")
    assert daily.next_episode(approved_only=True) == "a"


def test_no_approval_file_builds_nothing(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, None)
    assert daily.next_episode(approved_only=True) is None
