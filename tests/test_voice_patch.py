"""A repaired few seconds replace the cached take of that scene, without buying anything (owner, 27 Dec 2026)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/longform"))
import build_episode as be  # noqa: E402

EP = {"scenes": [{"id": 0, "narration_bn": "প্রথম কথা।"}, {"id": 1, "narration_bn": "খড়ের গোছায় আগুন।"}]}


def patch(root, text):
    (root / "x").mkdir(parents=True)
    (root / "x/1.wav").write_bytes(b"new")
    (root / "x/1.json").write_text(json.dumps({"text": text, "duration": 2.5, "sentences": [{"start": 0, "end": 2.5, "text": text}]}))


def test_patch_replaces_only_its_scene(tmp_path):
    patch(tmp_path / "p", "খড়ের গোছায় আগুন।")
    before = be.missing_takes(EP, tmp_path)
    assert be.apply_voice_patches("x", EP, tmp_path, tmp_path / "p") == [1]
    assert (before, be.missing_takes(EP, tmp_path)) == (2, 1)


def test_patch_for_other_words_stops_the_build(tmp_path):
    patch(tmp_path / "p", "অন্য কথা।")
    with pytest.raises(SystemExit):
        be.apply_voice_patches("x", EP, tmp_path, tmp_path / "p")
