"""An extra vertical Short from another moment of a finished episode (no new pictures or voice needed).

    python tools/longform/extra_short.py EPISODE "41,42,43,44,46,47" "SHORT TITLE 😨" output/longform/EPISODE/short2

Uses the episode's voiced clips (output/longform/EPISODE/voiced.json) and painted pictures; writes OUTDIR/short.mp4.
Pick scenes that end on a cliffhanger, never the ending itself.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "tools/longform"
sys.path.insert(0, str(LF))
import build_episode as be  # noqa: E402


def main(name: str, scene_ids: str, title: str, out: str) -> Path:
    ep = json.loads((LF / "episodes" / f"{name}.json").read_text())
    voiced = json.loads((ROOT / "output/longform" / name / "voiced.json").read_text())
    o = Path(out)
    o.mkdir(parents=True, exist_ok=True)
    phrases, scenes, total = be.assemble(ep, voiced, o)
    spec, _ = be.plan(ep, phrases, scenes, total, o)
    ep["short"] = {"scenes": [int(x) for x in scene_ids.split(",")], "title": title}
    if not be.teaser(ep, phrases, scenes, spec, o):
        sys.exit("no scenes picked")
    subprocess.run([sys.executable, str(ROOT / "tools/short/make_short.py"), str(o / "short.json"),
                    str(o / "short.mp4")], check=True)
    return o / "short.mp4"


if __name__ == "__main__":
    print(main(*sys.argv[1:5]))
