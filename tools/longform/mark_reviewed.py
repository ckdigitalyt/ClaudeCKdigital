"""Record that an episode's pictures were reviewed at full size (the upload check needs this).

    python tools/longform/mark_reviewed.py EPISODE ID[=COUNTS] [ID[=COUNTS] ...]
    python tools/longform/mark_reviewed.py EPISODE --set faces clothes vehicles place food hands strangers text feeling
    python tools/longform/mark_reviewed.py EPISODE --framing heads subject foreheads parts holds     (after framing.py, last of all)

Run it only after looking at each picture at full size against its prompt and tools/longform/RULES.md. It downloads
the pictures from voice-test-results:sheets/<episode>/ (the exact files a build uses) and writes their sha1 to
tools/longform/reviewed/<episode>.json. The pictures must be named: marking a whole episode in one go is refused, because
that is how poor pictures reached the picnic video (28 Dec 2026). --set comes last, after all the pictures were laid
side by side; name each check of preflight.SET_CHECKS that the whole set passes. Without it nothing is built or released.

COUNTS is required for every picture that shows people (owner, 31 Dec 2026: a foot with six toes and an old man with three
hands had passed). Look at the enlarged tiles of zoom_sheets.py and write what you COUNT, person by person:
    s10=h5,h4,f3/h5,h2     two people: hands with 5 and 4 visible digits and a foot with 3 / hands with 5 and 2
    s16b=-                 one person, no hand or foot in the picture (covered, behind the back, outside the frame)
    s15b=far               everybody too small or turned away for digits to show; arms and legs checked, two each
More than two hands or two feet for one person, or more than five digits, is refused: repaint the picture.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

LF = Path(__file__).resolve().parent
REPO = "ckdigitalyt/ClaudeCKdigital"


def fetch(name: str, pid: str) -> bytes | None:
    own = LF / "retouched" / name / f"{pid}.jpg"  # a retouched copy is what the build uses (fill_from_sheets.sh)
    if own.exists():
        return own.read_bytes()
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/sheets/{name}/{pid}.jpg?ref=voice-test-results",
                        "-H", "Accept: application/vnd.github.raw"], capture_output=True)
    return r.stdout if r.returncode == 0 and r.stdout[:2] == b"\xff\xd8" else None


def bad_count(text: str) -> str | None:
    """Why this count cannot be right, or None."""
    if text == "far":
        return None
    for n, person in enumerate(text.split("/"), 1):
        if person == "-":
            continue
        parts = person.split(",")
        if not all(re.fullmatch(r"[hf]\d+", x) for x in parts):
            return f"cannot read {person!r} (h5 = a hand with 5 visible digits, f3 = a foot with 3, - = none visible)"
        for k, what in (("h", "hands"), ("f", "feet")):
            got = [int(x[1:]) for x in parts if x[0] == k]
            if len(got) > 2:
                return f"person {n} has {len(got)} {what}: repaint"
            if any(d > 5 for d in got):
                return f"person {n} has {max(got)} digits on one of the {what}: repaint"
    return None


def main() -> None:
    name = sys.argv[1]
    counts = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
    only = {a.split("=", 1)[0] for a in sys.argv[2:]}
    ep = json.loads((LF / "episodes" / f"{name}.json").read_text())
    from preflight import picture_ids
    rf = LF / "reviewed" / f"{name}.json"
    rf.parent.mkdir(exist_ok=True)
    seen = json.loads(rf.read_text()) if rf.exists() else {}
    if sys.argv[2:3] in (["--set"], ["--framing"]):
        from preflight import FRAMING_CHECKS, SET_CHECKS, framing_sha, set_sha
        what = sys.argv[2][2:]
        checks, sha = (SET_CHECKS, set_sha) if what == "set" else (FRAMING_CHECKS, framing_sha)
        passed = sys.argv[3:]
        if unknown := [k for k in passed if k not in checks]:
            sys.exit(f"unknown checks: {unknown}; the checks are:\n" + "\n".join(f"  {k}: {v}" for k, v in checks.items()))
        left = [k for k in checks if k not in passed]
        seen[f"_{what}"] = {"sha": sha(ep, seen), "passed": sorted(passed)}
        rf.write_text(json.dumps(dict(sorted(seen.items())), indent=1) + "\n")
        print(f"{what} review saved" + (f"; still not passed: {left}" if left else ", all checks passed"))
        return
    if not only and not ep.get("film"):
        sys.exit("name the pictures you looked at at full size; a whole episode is never marked in one go")
    if ep.get("film"):  # code-drawn: one fingerprint for all the drawings
        from film import film_sha
        seen["film"] = film_sha(ep)
    from preflight import people_ids
    if not ep.get("film"):
        need = people_ids(ep)
        wrong = [f"  {i}: {w}" for i, c in counts.items() if (w := bad_count(c))]
        wrong += [f"  {i}: shows people, so write the count, e.g. {i}=h5,f5 (or {i}=-)" for i in sorted(only & need - set(counts))]
        if wrong:
            sys.exit("nothing marked:\n" + "\n".join(wrong))
    for pid in picture_ids(ep):
        if only and pid not in only:
            continue
        data = fetch(name, pid)
        if data is None:
            print(f"  {pid}: no picture on voice-test-results, not marked")
            continue
        seen[pid] = hashlib.sha1(data).hexdigest()
        if pid in counts:
            seen.setdefault("_counts", {})[pid] = f"{seen[pid][:8]} {counts[pid]}"  # tied to this exact file
    rf.write_text(json.dumps(dict(sorted(seen.items())), indent=1) + "\n")
    print(f"{sum(not k.startswith('_') for k in seen)} pictures marked reviewed in {rf.relative_to(LF.parents[1])}")


if __name__ == "__main__":
    sys.path.insert(0, str(LF))
    main()
