"""What already works for our audience (owner, 23 Dec 2026: "don't reinvent the wheel").

    python tools/longform/viral.py OUT.md

1. All-time most viewed long videos (3 min or more) of each competitor channel in channel.json.
2. YouTube search, most viewed first, for the phrases our audience searches (ghost stories, food history, Bengal
   history), in India and Bangladesh; the channels found there and their own most viewed videos.
Writes a markdown report (kept as a workflow artifact, not committed: the repository is public). About 2,500 quota
units.
"""
from __future__ import annotations

import collections
import datetime as dt
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report import API, iso_secs, token  # noqa: E402

QUERIES = {
    "bhoot": ["ভূতের গল্প", "bhuter golpo", "bengali horror story", "গ্রামবাংলার ভূতের গল্প", "নিশির ডাক",
              "সত্যি ভূতের ঘটনা"],
    "food": ["বাঙালির খাবারের ইতিহাস", "bengali food history", "মিষ্টির ইতিহাস", "সেকালের রান্না"],
    "history": ["বাংলার ইতিহাস", "সেকালের কলকাতা", "জমিদার বাড়ির ইতিহাস", "bengal history bangla"],
}


def get(H, path, **params):
    r = requests.get(API + path, headers=H, timeout=30, params=params)
    r.raise_for_status()
    return r.json()


def videos(H, ids):
    out = []
    ids = list(dict.fromkeys(ids))
    for k in range(0, len(ids), 50):
        out += get(H, "videos", part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50]))["items"]
    return [v for v in out if iso_secs(v["contentDetails"]["duration"]) >= 180]


def row(v, now):
    age = max(1.0, (now - dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).days)
    n = int(v["statistics"].get("viewCount", 0))
    s = iso_secs(v["contentDetails"]["duration"])
    t = v["snippet"]["title"][:110].replace("|", "/")
    return (n, f"| {n:,} | {n / age:,.0f} | {v['snippet']['publishedAt'][:10]} | {s // 60}:{s % 60:02d} | "
               f"{v['snippet']['channelTitle'][:30]} | [{t}](https://youtu.be/{v['id']}) |")


def top_of_channel(H, cid, n=400):
    ch = get(H, "channels", part="contentDetails,snippet,statistics", id=cid)["items"][0]
    up, ids, page = ch["contentDetails"]["relatedPlaylists"]["uploads"], [], None
    while len(ids) < n:
        res = get(H, "playlistItems", part="contentDetails", playlistId=up, maxResults=50,
                  **({"pageToken": page} if page else {}))
        ids += [i["contentDetails"]["videoId"] for i in res["items"]]
        page = res.get("nextPageToken")
        if not page:
            break
    return ch, videos(H, ids)


HEAD = ["| views | views/day | published | length | channel | title |", "|---|---|---|---|---|---|"]


def main(out: Path) -> None:
    import json
    H = {"Authorization": f"Bearer {token()}"}
    now = dt.datetime.now(dt.timezone.utc)
    lines = [f"# What already works — {now:%Y-%m-%d}", ""]
    comp = json.loads((Path(__file__).resolve().parent / "channel.json").read_text())["competitors"]
    found = collections.Counter()
    for lane, qs in QUERIES.items():
        vids = {}
        for q in qs:
            for region in ("IN", "BD"):
                try:
                    res = get(H, "search", part="snippet", q=q, type="video", order="viewCount", maxResults=50,
                              regionCode=region, relevanceLanguage="bn", videoDuration="medium")
                except Exception as e:  # noqa: BLE001
                    lines.append(f"search {q} {region} failed: {e}")
                    continue
                for it in res.get("items", []):
                    vids[it["id"]["videoId"]] = it["snippet"]["channelId"]
        vs = videos(H, vids)
        for v in vs:
            found[(lane, v["snippet"]["channelId"])] += int(v["statistics"].get("viewCount", 0))
        lines += [f"## Search, {lane}: most viewed long videos", "", *HEAD,
                  *[r for _, r in sorted((row(v, now) for v in vs), reverse=True)[:60]], ""]
    chans = list(dict.fromkeys(comp + [c for (_, c), _ in found.most_common(12)]))
    for cid in chans:
        try:
            ch, vs = top_of_channel(H, cid)
        except Exception as e:  # noqa: BLE001
            lines.append(f"channel {cid} failed: {e}")
            continue
        st = ch["statistics"]
        lines += [f"## {ch['snippet']['title']} — {st.get('subscriberCount')} subs, {st.get('viewCount')} views: "
                  f"all-time top", "", *HEAD, *[r for _, r in sorted((row(v, now) for v in vs), reverse=True)[:30]], ""]
    out.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
