"""Market research: the most-viewed recent videos for a set of searches (YouTube Data API; public data only).

    python tools/research/yt_search.py OUT.json DAYS "query one" "query two" ...

For each query: search (order=viewCount, published in the last DAYS days, Bengali relevance), then the videos'
views, length and channel. Writes one list sorted by views a day. Each search costs 100 quota units.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bvg.upload import _service  # noqa: E402


def secs(iso: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def main(out: str, days: str, *queries: str) -> None:
    yt = _service()
    now = dt.datetime.now(dt.timezone.utc)
    after = (now - dt.timedelta(days=int(days))).isoformat().replace("+00:00", "Z")
    seen, rows = set(), []
    for q in queries:
        ids = []
        for dur in ("medium", "long"):  # 4-20 min and 20+ min: long-form only, no Shorts
            r = yt.search().list(part="id", q=q, type="video", order="viewCount", publishedAfter=after,
                                 relevanceLanguage="bn", videoDuration=dur, maxResults=25).execute()
            ids += [i["id"]["videoId"] for i in r.get("items", []) if i["id"]["videoId"] not in seen]
        seen.update(ids)
        for k in range(0, len(ids), 50):
            for v in yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50])).execute()["items"]:
                pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
                age = max((now - pub).total_seconds() / 86400, 0.5)
                views = int(v["statistics"].get("viewCount", 0))
                rows.append({"query": q, "id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"], "channel_id": v["snippet"]["channelId"],
                             "published": pub.date().isoformat(), "views": views, "per_day": int(views / age),
                             "comments": int(v["statistics"].get("commentCount", 0)), "minutes": round(secs(v["contentDetails"]["duration"]) / 60, 1)})
    subs, cids = {}, sorted({r["channel_id"] for r in rows})
    for k in range(0, len(cids), 50):  # 1 unit per 50: a hit on a small channel says more about its title and thumbnail
        for c in yt.channels().list(part="statistics", id=",".join(cids[k:k + 50])).execute().get("items", []):
            subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
    for r in rows:
        r["subs"] = subs.get(r["channel_id"])
    rows.sort(key=lambda r: -r["per_day"])
    Path(out).write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    print(len(rows), "videos")


if __name__ == "__main__":
    main(*sys.argv[1:])
