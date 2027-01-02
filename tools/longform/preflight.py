"""Checks a built episode before it is uploaded; any failure stops the upload (owner, 24 Dec 2026).

    python tools/longform/preflight.py EPISODE OUT_DIR IMG_DIR

What it checks, and why each is here:
  voice     every line was voiced by ElevenLabs. On 23 Dec the credits ran out and two videos were silently
            voiced by Maya, which the owner caught by ear.
  pictures  every picture in the video is the exact file a reviewer looked at at full size. reviewed/<ep>.json holds
            the sha1 of each reviewed picture (tools/longform/mark_reviewed.py writes it after a review). A picture
            repainted after the review, or never reviewed, blocks the upload. On 24 Dec a girl with four hands
            reached the owner.
  the set   all pictures were also looked at together, side by side, against SET_CHECKS below, and that set has not
            changed since. On 28 Dec the picnic video went public with a lorry that changed shape in every scene,
            European-looking faces and men with bindis: single pictures had passed, the set had not.
  framing   every shot was looked at as the film crops it, on framing.py's sheets, against FRAMING_CHECKS.
  cards     the end card is in the video, and the title card unless the episode is a documentary or sets "no_title_card".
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
SET_CHECKS = {  # each one a fault that reached a public video (picnic, 28 Dec 2026)
    "faces": "every face Bengali, the same person the same in every picture; ages right (a child is a child)",
    "clothes": "clothes and jewellery right for the time and person: no bindi on a man, no bangles, chain or bindi on a widow",
    "vehicles": "every vehicle, boat or recurring object is the same one in all its pictures, wheels and rails right",
    "place": "season, trees, houses and river are Bengal's in that month; no hills, no bare European trees, one colour tone",
    "food": "food looks like the dish named, on a period plate",
    "hands": "hands, fingers, feet and toes counted zoomed in, every person",
    "strangers": "nobody in a picture who is not in the line; empty scenes are empty",
    "text": "no letters, signs or painter's signature; nothing modern, no wire on a lantern",
    "feeling": "calm natural expressions, nobody grimacing or laughing wide",
}
FRAMING_CHECKS = {  # looked at on framing.py's sheets, first and last frame of every shot (groom's party, 1 Jan 2027)
    "heads": "no head or face cut by the edge, at the start or at the end of the move",
    "subject": "what the line names is inside the frame all the time",
    "foreheads": "every man's and boy's face enlarged until the brow fills the tile: no red or dark dot, and a man cannot be taken for a girl",
    "parts": "parts of objects and animals counted: two scissor rings and two blades, one snake one head, one pipe per hookah",
    "holds": "framing.py lists no picture held too long",
}
MIN_SECONDS = {"cartoon": 150, "default": 360}


def sha1(p: Path) -> str:
    return hashlib.sha1(p.read_bytes()).hexdigest()


def set_sha(ep: dict, seen: dict) -> str:
    """One fingerprint for all the video's reviewed pictures together: repainting any one asks for a new look at the set."""
    ids = [sh["id"] for sc in ep["scenes"] for sh in sc["shots"] if not sh.get("reuse")]
    return hashlib.sha1("".join(f"{i}:{seen.get(i)};" for i in sorted(ids)).encode()).hexdigest()


def check_set(name: str, ep: dict) -> list[str]:
    rf = LF / "reviewed" / f"{name}.json"
    seen = json.loads(rf.read_text()) if rf.exists() else {}
    if ep.get("film"):
        return []
    s = seen.get("_set", {})
    if s.get("sha") != set_sha(ep, seen):
        return ["set: the pictures were not reviewed side by side since the last change (mark_reviewed.py NAME --set ...)"]
    left = [k for k in SET_CHECKS if k not in s.get("passed", [])]
    return [f"set: not passed: {', '.join(left)}"] if left else []


def framing_sha(ep: dict, seen: dict) -> str:
    """Fingerprint of how every shot is cropped and moved, tied to the pictures: a change of either asks for a new look."""
    shots = [{k: v for k, v in sh.items() if k not in ("p", "chars", "props", "place", "period")} for sc in ep["scenes"] for sh in sc["shots"]]
    return hashlib.sha1((json.dumps(shots, sort_keys=True) + set_sha(ep, seen)).encode()).hexdigest()


def check_framing(name: str, ep: dict) -> list[str]:
    """The film's own crop was looked at before the long build. Notes alone did not do it: the rule to run framing.py stood
    in LEARNINGS.md three times, and the groom's party was still built with heads cut off in nine shots (1 Jan 2027)."""
    if ep.get("film"):
        return []
    rf = LF / "reviewed" / f"{name}.json"
    seen = json.loads(rf.read_text()) if rf.exists() else {}
    s = seen.get("_framing", {})
    if s.get("sha") != framing_sha(ep, seen):
        return [f"framing: run framing.py {name}, look at every sheet, then mark_reviewed.py {name} --framing {' '.join(FRAMING_CHECKS)}"]
    left = [k for k in FRAMING_CHECKS if k not in s.get("passed", [])]
    return [f"framing: not passed: {', '.join(left)}"] if left else []


def picture_ids(ep: dict) -> list[str]:
    ids = [sh["id"] for sc in ep["scenes"] for sh in sc["shots"] if not sh.get("reuse")]
    return ids + [t["id"] for t in ep.get("thumb_art", [])]


def people_ids(ep: dict) -> set[str]:
    """Pictures whose prompt shows people: each needs a count of hands, feet and digits (mark_reviewed.py)."""
    from images_cf import shows_people
    return {sh["id"] for sc in ep["scenes"] for sh in sc["shots"] if not sh.get("reuse") and sh.get("p") and shows_people(sh)}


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
    counts = seen.get("_counts", {})
    uncounted = [i for i in sorted(people_ids(ep)) if counts.get(i, "").split(" ")[0] != str(seen.get(i))[:8]]
    return ([f"pictures not reviewed at full size: {', '.join(bad)}"] if bad else []) + (
        [f"hands, feet and digits not counted: {', '.join(uncounted)} (mark_reviewed.py ID=COUNTS)"] if uncounted else [])


def check_cards(ep: dict, out: Path) -> list[str]:
    rj = out / "render.json"
    if not rj.exists():
        return ["cards: render.json missing"]
    spec = json.loads(rj.read_text())
    fails = []
    if not any(o.get("style") == "endcard" for o in spec.get("overlays", [])):
        fails.append("cards: no end card")
    # a documentary opens straight inside its scene: no pause, no title card (2 Jan 2027: this stopped a finished 75-minute build)
    if not ep.get("no_title_card") and ep.get("format") != "documentary" and not spec.get("card_t"):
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
    return check_voice(out) + check_pictures(name, ep, img_dir) + check_set(name, ep) + check_framing(name, ep) + check_cards(ep, out) + check_video(ep, out)


if __name__ == "__main__":
    name, out, img = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    fails = check(name, json.loads((LF / "episodes" / f"{name}.json").read_text()), out, img)
    print("\n".join(fails) or "preflight passed")
    sys.exit(1 if fails else 0)
