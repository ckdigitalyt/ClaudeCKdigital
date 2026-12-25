"""An episode's lane must be one the description writer and the playlists know (choruibhati's build failed on one, 25 Dec 2026)."""
import json
import sys
from pathlib import Path

LF = Path(__file__).resolve().parents[1] / "tools" / "longform"
sys.path.insert(0, str(LF))
import playlists  # noqa: E402
import seo  # noqa: E402


def test_every_episode_lane_is_known():
    bad = {}
    for f in sorted((LF / "episodes").glob("*.json")):
        ep = json.loads(f.read_text())
        if "scenes" in ep and (ln := playlists.lane(ep)) not in seo.LANE.keys() & playlists.PLAYLISTS.keys():
            bad[f.stem] = ln
    assert not bad, bad
