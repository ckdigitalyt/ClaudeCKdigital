"""Every character a picture names must be described in the episode (25 Dec 2026: a wrong name stopped a paint run)."""
import glob
import json


def test_shot_characters_exist():
    bad = []
    for f in glob.glob("tools/longform/episodes/*.json"):
        e = json.load(open(f, encoding="utf-8"))
        if not isinstance(e, dict) or "scenes" not in e or "characters" not in e:
            continue
        pics = [h for s in e["scenes"] for h in s.get("shots", [])] + e.get("thumb_art", [])
        bad += [(f, h.get("id"), c) for h in pics for c in h.get("chars", []) if c not in e["characters"]]
    assert not bad, bad
