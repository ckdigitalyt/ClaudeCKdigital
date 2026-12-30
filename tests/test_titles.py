import json
from pathlib import Path

LF = Path(__file__).resolve().parents[1] / "tools/longform"


def test_titles_are_short_and_match_the_episode_files():  # owner, 31 Dec 2026: "in many cases it's too long"
    for name, title in json.loads((LF / "titles.json").read_text()).items():
        assert 30 <= len(title) <= 65, (name, len(title))
        assert json.loads((LF / "episodes" / f"{name}.json").read_text())["youtube"]["title"] == title, name
