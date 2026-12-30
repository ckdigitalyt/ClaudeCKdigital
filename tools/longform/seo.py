"""Search metadata of the long videos: audit what is live, and fix it (owner, 23 Dec 2026).

    python tools/longform/seo.py            -> audit every long video in published.json
    python tools/longform/seo.py --apply    -> also rewrite descriptions/tags that break a rule

Rules (YouTube Help and the 2026 guides that agree with it):
- The first ~100 characters of the description show in search and under the video: they must carry the story's
  own keyword (episode "keyword", e.g. "বোবায় ধরা") and the lane phrase people search ("ভূতের গল্প",
  "বাঙালির খাবারের ইতিহাস", "বাংলার ইতিহাস").
- At most 15 hashtags (more and YouTube ignores all of them); the first three show above the title, so they are the
  story keyword, the lane keyword and its romanised form (many viewers search "bhuter golpo" in Latin letters).
- Tags: at most 500 characters as YouTube counts them (a tag with a space counts 2 more for its quotes, plus a
  comma between tags); story keyword first. Tags matter little for ranking (YouTube: mainly misspellings).
- Chapters: first at 0:00, at least 3, each at least 10 s.
- Every link must work for a viewer: the lane playlist (not the old sekal one for food videos), no link to a
  Short that is not public.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "tools" / "longform"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(LF))
from playlists import lane  # noqa: E402

LANE = {
    "bhoot": ("ভূতের গল্প", "#ভূতেরগল্প", ["ভূতের গল্প", "bhuter golpo", "bengali horror story", "bangla bhuter golpo"]),
    "food": ("বাঙালির খাবারের ইতিহাস", "#বাঙালিরখাবারেরইতিহাস",
             ["বাঙালির খাবারের ইতিহাস", "bengali food history", "সেকালের রান্না", "bangla itihas"]),
    "history": ("বাংলার ইতিহাস", "#বাংলারইতিহাস", ["বাংলার ইতিহাস", "সেকালের গল্প", "bengali history", "bangla itihas"]),
}
ROMAN = {"bhoot": "#bhutergolpo", "food": "#bengalifoodhistory", "history": "#banglaritihas"}
SHORT_LINE = re.compile(r"^▶ ছোট্ট ঝলক \(Short\): https://youtube\.com/shorts/([\w-]+)\n?", re.M)
PL_LINE = re.compile(r"^▶ [^\n]*এক প্লেলিস্টে: https://www\.youtube\.com/playlist\?list=([\w-]+)$", re.M)


def tag_len(tags) -> int:
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


def chapters_ok(desc: str) -> bool:
    ts = re.findall(r"^(\d+):(\d\d) ", desc, re.M)
    secs = [int(m) * 60 + int(s) for m, s in ts]
    return len(secs) >= 3 and secs[0] == 0 and all(b - a >= 10 for a, b in zip(secs, secs[1:]))


def fix(ep: dict, desc: str, tags: list, chan: dict, public: set) -> tuple[str, list, list]:
    """The description and tags with every rule applied, and the list of problems found."""
    probs = []
    ln = lane(ep)
    phrase, lane_tag, lane_tags = LANE[ln]
    kw = ep.get("keyword") or ep["youtube"]["title"].split("|")[-1].strip()  # short titles have no "|" part
    head = f"{kw} · {phrase} · গল্পজানলা"
    first = desc[:100]
    if kw not in first or phrase not in first:
        probs.append("keyword not in the first 100 characters")
        desc = head + "\n\n" + desc if not desc.startswith(f"{kw} · ") else head + desc.split("\n", 1)[-1]
    for sid in SHORT_LINE.findall(desc):
        if sid not in public:
            probs.append(f"links Short {sid}, which is not public")
            desc = re.sub(rf"^▶ ছোট্ট ঝলক \(Short\): https://youtube\.com/shorts/{re.escape(sid)}\n?", "", desc,
                          flags=re.M)
    want_pl = (chan.get("lane_playlists") or {}).get(ln)
    label = {"bhoot": "সব ভূতের গল্প", "food": "বাঙালির খাবারের ইতিহাসের সব গল্প"}.get(ln, "বাংলার ইতিহাসের সব গল্প")
    for m in PL_LINE.finditer(desc):
        if want_pl and m.group(1) not in (want_pl, chan.get("playlist_id")):
            probs.append("links the wrong playlist")
            desc = desc.replace(m.group(0), f"▶ {label} এক প্লেলিস্টে: https://www.youtube.com/playlist?list={want_pl}")
    tags_in = re.findall(r"#[^\s#]+", desc)
    kw_tag = "#" + re.sub(r"\s+", "", kw)
    want_first = [kw_tag, lane_tag, ROMAN[ln]]  # a searchable romanised third; the channel tag has no search value
    if tags_in[:3] != want_first or len(tags_in) > 15:
        probs.append(f"hashtags {tags_in[:3]}… ({len(tags_in)})")
        rest = [t for t in tags_in if t not in want_first][:15 - len(want_first)]
        desc = re.sub(r"\n*(#[^\s#]+\s*)+$", "", desc.rstrip())  # the hashtag line at the end
        desc = desc.rstrip() + "\n\n" + " ".join(want_first + rest)
    if not chapters_ok(desc):
        probs.append("chapters missing or broken")
    t = [kw] + [x for x in tags if x != kw]
    for x in lane_tags:
        if x not in t:
            t.insert(2, x)
    seen, out = set(), []
    for x in t:
        if x.lower() not in seen:
            seen.add(x.lower())
            out.append(x)
    while tag_len(out) > 480:
        out.pop()
    if {x.lower() for x in out} != {x.lower() for x in tags}:  # YouTube returns tags in its own order
        probs.append(f"tags ({tag_len(tags)} chars)")
    return desc[:5000], out, probs


def main(apply: bool) -> int:
    from bvg.upload import _service
    yt = _service()
    chan = json.loads((LF / "channel.json").read_text())
    pub = json.loads((LF / "published.json").read_text())
    eps = {n: v for n, v in pub.items() if isinstance(v, dict) and v.get("video")}
    allids = [x for v in eps.values() for x in [v["video"], v.get("short"), *v.get("extra_shorts", [])] if x]
    items = {}
    for k in range(0, len(allids), 50):
        for it in yt.videos().list(part="snippet,status", id=",".join(allids[k:k + 50])).execute().get("items", []):
            items[it["id"]] = it
    public = {i for i, it in items.items() if it["status"]["privacyStatus"] == "public"}
    for name, v in eps.items():
        it = items.get(v["video"])
        f = LF / "episodes" / f"{name}.json"
        if not it or not f.exists():
            print(f"{name}: not found")
            continue
        ep = json.loads(f.read_text())
        sn = it["snippet"]
        desc, tags, probs = fix(ep, sn.get("description", ""), sn.get("tags", []), chan, public)
        extra = []
        if sn.get("defaultLanguage") != "bn" or sn.get("defaultAudioLanguage") != "bn":
            extra.append(f"language {sn.get('defaultLanguage')}/{sn.get('defaultAudioLanguage')}")
        print(f"{name} ({v['video']}, {it['status']['privacyStatus']}, category {sn.get('categoryId')}): "
              + ("; ".join(probs + extra) or "ok"))
        print("   starts: " + desc[:110].replace("\n", " / "))
        if apply and (probs or extra):
            body = {"id": v["video"], "snippet": {"title": sn["title"], "categoryId": sn["categoryId"],
                                                   "description": desc, "tags": tags, "defaultLanguage": "bn",
                                                   "defaultAudioLanguage": "bn"}}
            yt.videos().update(part="snippet", body=body).execute()
            print("   fixed")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
