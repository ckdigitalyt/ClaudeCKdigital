"""Checks a built episode before it is uploaded; any failure stops the upload (owner, 24 Dec 2026).

    python tools/longform/preflight.py EPISODE OUT_DIR IMG_DIR

What it checks, and why each is here:
  voice     every line was voiced by ElevenLabs. On 23 Dec the credits ran out and two videos were silently
            voiced by Maya, which the owner caught by ear.
  pictures  every picture in the video is the exact file a reviewer looked at at full size. reviewed/<ep>.json holds
            the sha1 of each reviewed picture (tools/longform/mark_reviewed.py writes it after a review). A picture
            repainted after the review, or never reviewed, blocks the upload. On 24 Dec a girl with four hands
            reached the owner.
  cards     the end card is in the video, and the title card unless the episode sets "no_title_card".
  video     1920x1080, an audio track, not silent, and long enough for its format.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

LF = Path(__file__).resolve().parent
sys.path.insert(0, str(LF))
MIN_SECONDS = {"cartoon": 150, "default": 360}


def sha1(p: Path) -> str:
    return hashlib.sha1(p.read_bytes()).hexdigest()


def picture_ids(ep: dict) -> list[str]:
    ids = [sh["id"] for sc in ep["scenes"] for sh in sc["shots"] if not sh.get("reuse")]
    return ids + [t["id"] for t in ep.get("thumb_art", [])]


def check_voice(out: Path) -> list[str]:
    vj = out / "voiced.json"
    if not vj.exists():
        return ["voice: voiced.json missing"]
    eng = json.loads(vj.read_text()).get("tts_engine")
    return [] if eng == "eleven" else [f"voice: narration was voiced with {eng!r}, not ElevenLabs"]


def check_pictures(name: str, ep: dict, img_dir: Path) -> list[str]:
    rf = LF / "reviewed" / f"{name}.json"
    seen = json.loads(rf.read_text()) if rf.exists() else {}
    if ep.get("film"):
        from film import film_sha
        return [] if seen.get("film") == film_sha(ep) else ["film: the drawings changed since the review, or were never reviewed"]
    bad = []
    for i in picture_ids(ep):
        f = img_dir / f"{i}.jpg"
        if not f.exists():
            if i.startswith("t"):
                continue  # thumbnail art is optional for the video itself
            bad.append(f"{i} missing")
        elif seen.get(i) != sha1(f):
            bad.append(f"{i} {'changed since review' if i in seen else 'never reviewed'}")
    return [f"pictures not reviewed at full size: {', '.join(bad)}"] if bad else []


def check_cards(ep: dict, out: Path) -> list[str]:
    rj = out / "render.json"
    if not rj.exists():
        return ["cards: render.json missing"]
    spec = json.loads(rj.read_text())
    fails = []
    if not any(o.get("style") == "endcard" for o in spec.get("overlays", [])):
        fails.append("cards: no end card")
    if not ep.get("no_title_card") and not spec.get("card_t"):
        fails.append("cards: no title card (set \"no_title_card\": true in the episode to allow that)")
    return fails


def probe(video: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                        "-of", "json", str(video)], capture_output=True, text=True)
    return json.loads(r.stdout or "{}")


def mean_volume(video: Path) -> float:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-t", "120", "-i", str(video), "-vn", "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "mean_volume:" in line:
            return float(line.split("mean_volume:")[1].split("dB")[0])
    return -99.0


def check_video(ep: dict, out: Path) -> list[str]:
    v = out / "video.mp4"
    if not v.exists():
        return ["video: video.mp4 missing"]
    p = probe(v)
    streams = p.get("streams", [])
    vs = [s for s in streams if s.get("codec_type") == "video"]
    fails = []
    if not vs or (vs[0].get("width"), vs[0].get("height")) != (1920, 1080):
        fails.append(f"video: not 1920x1080 ({vs[0].get('width')}x{vs[0].get('height')})" if vs else "video: no picture")
    if not any(s.get("codec_type") == "audio" for s in streams):
        fails.append("video: no audio track")
    elif mean_volume(v) < -40:
        fails.append("video: audio is near silent")
    dur = float(p.get("format", {}).get("duration", 0))
    need = MIN_SECONDS.get(ep.get("format", ""), MIN_SECONDS["default"])
    if dur < need:
        fails.append(f"video: {dur:.0f}s is shorter than {need}s")
    return fails


def check(name: str, ep: dict, out: Path, img_dir: Path) -> list[str]:
    return check_voice(out) + check_pictures(name, ep, img_dir) + check_cards(ep, out) + check_video(ep, out)


if __name__ == "__main__":
    name, out, img = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    fails = check(name, json.loads((LF / "episodes" / f"{name}.json").read_text()), out, img)
    print("\n".join(fails) or "preflight passed")
    sys.exit(1 if fails else 0)
