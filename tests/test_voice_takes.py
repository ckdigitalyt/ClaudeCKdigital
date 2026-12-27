"""Lines recorded through the ElevenLabs connector are used instead of buying them again (owner, 27 Dec 2026)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools/longform")]
import voice_takes as vt  # noqa: E402
from bvg import tts  # noqa: E402
from bvg.config import load_config  # noqa: E402

EP = {"scenes": [{"id": 0, "narration_bn": "আজ সকালে গ্রামের সবাই স্টেশনে গেল।"}]}


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_recorded_line_is_used_without_the_api(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "_TAKES", tmp_path / "takes")
    monkeypatch.setattr(tts, "_TAKES_USED", set())
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    monkeypatch.setattr(tts.requests, "post", lambda *a, **k: pytest.fail("bought again"))
    line, = vt.lines(EP)
    f = tmp_path / "takes/x" / f"{line['key']}.mp3"
    f.parent.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=300:duration=3", str(f)], check=True)
    cfg = load_config(None)
    info = tts._synth_scene(EP["scenes"][0], "eleven", cfg, tmp_path)
    assert 2.5 < info["duration"] < 3.5
    with pytest.raises(tts.EngineUnavailable):  # a retry must not get the same bad take again
        tts.e_eleven(line["text"], cfg, tmp_path / "o.wav", role="NARRATOR")


def test_every_line_of_a_real_episode_has_a_voice_and_settings():
    ls = vt.lines(json.loads((ROOT / "tools/longform/episodes/prothom_rail.json").read_text()))
    assert len(ls) > 30 and all(x["voice_id"] and x["text"] and x["voice_settings"]["stability"] for x in ls)


def test_a_voiced_episode_is_never_recorded_again():
    assert "already voiced" in vt.refuse("prothom_rail")
