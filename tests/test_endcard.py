"""The end card says "নতুন গল্প" (owner's rule), also in a film that sets no text of its own (picnic and soap, 31 Dec 2026)."""
from pathlib import Path


def test_default_end_card_follows_the_rule():
    src = (Path(__file__).resolve().parents[1] / "tools/longform/build_episode.py").read_text()
    assert "আবার ফিরব সেকালে" not in src
    assert "আবার নতুন গল্প" in src
