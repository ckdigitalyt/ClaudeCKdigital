"""Record that an episode's pictures were reviewed at full size (the upload check needs this).

    python tools/longform/mark_reviewed.py EPISODE [ID ...]

Run it only after looking at each picture at full size against its prompt and tools/longform/RULES.md. It downloads
the pictures from voice-test-results:sheets/<episode>/ (the exact files a build uses) and writes their sha1 to
tools/longform/reviewed/<episode>.json. With IDs, only those pictures are (re)marked; without, all of them.
"""
from __future__ import annotations

import hashlib
import json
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


def main() -> None:
    name, only = sys.argv[1], set(sys.argv[2:])
    ep = json.loads((LF / "episodes" / f"{name}.json").read_text())
    from preflight import picture_ids
    rf = LF / "reviewed" / f"{name}.json"
    rf.parent.mkdir(exist_ok=True)
    seen = json.loads(rf.read_text()) if rf.exists() else {}
    if ep.get("film"):  # code-drawn: one fingerprint for all the drawings
        from film import film_sha
        seen["film"] = film_sha(ep)
    for pid in picture_ids(ep):
        if only and pid not in only:
            continue
        data = fetch(name, pid)
        if data is None:
            print(f"  {pid}: no picture on voice-test-results, not marked")
            continue
        seen[pid] = hashlib.sha1(data).hexdigest()
    rf.write_text(json.dumps(dict(sorted(seen.items())), indent=1) + "\n")
    print(f"{len(seen)} pictures marked reviewed in {rf.relative_to(LF.parents[1])}")


if __name__ == "__main__":
    sys.path.insert(0, str(LF))
    main()
