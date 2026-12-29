import datetime as dt
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools" / "longform"))
import release  # noqa: E402
import scorecard as sc  # noqa: E402

FULL = {"topic": "t", "title": "t", "thumb": "t", "new_thing": "n",
        "forecast": {"impressions": 500, "ctr": 4.5, "views7": 40, "hold30": 70, "why": "w"}}


def test_forecast_must_be_complete():
    assert sc.missing_forecast("a", {"a": FULL}) == []
    assert "forecast.ctr" in sc.missing_forecast("a", {"a": {**FULL, "forecast": {**FULL["forecast"], "ctr": None}}})
    assert sc.missing_forecast("b", {"a": FULL})


def test_results_come_due():
    today = dt.date(2026, 12, 31)
    assert sc.due({"a": {**FULL, "public": "2026-12-27"}}, today) == ["a: day-2 result"]
    assert sc.due({"a": {**FULL, "public": "2026-12-29"}}, today) == []
    assert sc.due({"a": {"public": "2026-12-01", "day2": {"x": 1}, "day7": {"x": 1}}}, today) == ["a: cause and lesson"]


def test_only_a_confirmed_upload_is_released(tmp_path, monkeypatch):
    (tmp_path / "published.json").write_text(json.dumps({"a": {"video": "NEWID"}}))
    (tmp_path / "scorecard.json").write_text(json.dumps({"a": FULL}))
    (tmp_path / "confirmed.txt").write_text("# VIDEO | date | words\nOLDID | 2026-12-29 | yes\n")
    monkeypatch.setattr(release, "LF", tmp_path)
    monkeypatch.setattr(sc, "LF", tmp_path)
    monkeypatch.setattr("bvg.upload._service", lambda: None)
    calls = []
    monkeypatch.setattr(release, "set_status", lambda *a, **k: calls.append(a))
    with pytest.raises(SystemExit, match="has not confirmed NEWID"):
        run_release()
    assert not calls
    (tmp_path / "confirmed.txt").write_text("NEWID | 2026-12-29 | yes\n")
    run_release()
    assert calls[0][1] == "NEWID"


def run_release():
    release.main(["release", "a", "--at", "2099-01-01T18:00:00"])
