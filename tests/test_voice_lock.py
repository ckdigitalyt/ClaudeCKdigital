import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
import build_episode as b  # noqa: E402


def test_a_voiced_script_is_final(tmp_path, monkeypatch):
    monkeypatch.setattr(b, "VOICE_LOCK", tmp_path / "locked.json")
    monkeypatch.delenv("REVOICE_OK", raising=False)
    ep = {"title": "one", "scenes": [{"narration_bn": "ক"}]}
    b.check_voice_lock("x", ep, 1)  # never voiced: free to voice
    b.lock_voice("x", ep)
    b.check_voice_lock("x", {**ep, "title": "two"}, 0)  # a new title costs no voice
    with pytest.raises(SystemExit):
        b.check_voice_lock("x", {**ep, "scenes": [{"narration_bn": "খ"}]}, 0)
    with pytest.raises(SystemExit):
        b.check_voice_lock("x", ep, 1)  # the takes are gone: paying again needs the owner
    monkeypatch.setenv("REVOICE_OK", "x")
    b.check_voice_lock("x", ep, 1)
