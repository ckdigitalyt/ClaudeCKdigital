"""No voice credits on a weak topic (owner, 26 Dec 2026: "remember these points to avoid all these mistakes going forward").

Every new episode's reviews/NAME.md needs these lines; build_episode.py refuses to voice it without them:

    lane: everyday-life
    proof: VIDEO_ID | channel | 2560 subs | 562021 views | 2026-12-08          (three or more, from three different channels)
    failed: 4 of 11                                                            (tries on the same theme that stayed under 1,000 views)
    promise: what the title and thumbnail promise, in one sentence
    opens on: what the first picture shows and the first sentence says         (the same thing, not a later or earlier time)

A proof counts when the channel has under 50,000 subscribers, the video passed 10,000 views and is at most 45 days older than the review
line "reviewed: YYYY-MM-DD". Find them with research.yml (study=starts, and study=videos).
    python tools/longform/topic_gate.py NAME
"""
import datetime as dt
import re
import sys
from pathlib import Path

LF = Path(__file__).resolve().parent
MIN_PROOFS, MAX_SUBS, MIN_VIEWS, MAX_AGE = 3, 50_000, 10_000, 45


def problems(text: str) -> list[str]:
    def field(k: str) -> list[str]:
        return [m.strip() for m in re.findall(rf"(?mi)^\s*(?:[-*]\s*)?{re.escape(k)}:[ \t]*(\S.*)$", text)]

    bad = []
    if field("lane")[:1] != ["everyday-life"]:
        bad.append("lane: must be everyday-life (how Bengalis lived 50-150 years ago); no ghost stories for now")
    try:
        day = dt.date.fromisoformat(field("reviewed")[0])
    except (IndexError, ValueError):
        return bad + ["reviewed: YYYY-MM-DD is missing"]
    good = set()
    for p in field("proof"):
        c = [x.strip() for x in p.split("|")]
        try:
            subs, views = (int(re.sub(r"\D", "", c[i])) for i in (2, 3))
            age = (day - dt.date.fromisoformat(c[4])).days
        except (IndexError, ValueError):
            bad.append(f"proof line not readable: {p[:60]}")
            continue
        if re.fullmatch(r"[\w-]{11}", c[0]) and subs < MAX_SUBS and views >= MIN_VIEWS and 0 <= age <= MAX_AGE:
            good.add(c[1])
    if len(good) < MIN_PROOFS:
        bad.append(f"only {len(good)} small channels with a recent success on this theme; {MIN_PROOFS} needed")
    m = re.match(r"(\d+) of (\d+)", (field("failed") or [""])[0])
    if not m:
        bad.append("failed: N of M is missing (count the tries that flopped too, not only the hits)")
    elif int(m[1]) * 2 > int(m[2]):
        bad.append(f"most tries on this theme failed ({m[0]})")
    bad += [f"{k}: is missing" for k in ("promise", "opens on") if not field(k)]
    return bad


def check(name: str) -> list[str]:
    f = LF / "reviews" / f"{name}.md"
    return problems(f.read_text()) if f.exists() else [f"no review file reviews/{name}.md"]


if __name__ == "__main__":
    out = check(sys.argv[1])
    print("\n".join(out) or "topic gate: passed")
    sys.exit(bool(out))
