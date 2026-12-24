import yaml
from pathlib import Path


def test_elevenlabs_only():
    """Owner, 24 Dec 2026: every video is voiced by ElevenLabs; no local fallback voice."""
    cfg = yaml.safe_load(Path(__file__).resolve().parents[1].joinpath("config.yaml").read_text())
    assert cfg["tts"]["engines"] == ["eleven"]


def test_cached_non_eleven_voicing_is_not_reused():
    src = Path(__file__).resolve().parents[1].joinpath("tools/longform/build_episode.py").read_text()
    assert 'voiced.get("tts_engine") != "eleven"' in src


def test_voicing_needs_the_deep_review():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "longform"))
    import build_episode
    g = build_episode.greenlit()
    assert "zamindar_heshel" in g and "patri_dekha" not in g
    src = Path(build_episode.__file__).read_text()
    assert "ep_path.stem not in greenlit()" in src
