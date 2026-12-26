"""How did channels like ours START? (owner, 26 Dec 2026) Public data only (YouTube Data API).

    python tools/research/channel_starts.py OUT.json DAYS "query one" "query two" ...

For each query two samples of long videos from the last DAYS days: the most viewed (winners) and the newest (ordinary channels, so
the result is not only survivors). Then, for every channel with at most MAX_VIDEOS uploads: its age, subscribers and every upload
with views, length and date. A search costs 100 quota units, everything else 1.
Limits: deleted or hidden early uploads are invisible, and views are today's totals, not first-week views.
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bvg.upload import _service  # noqa: E402
from yt_search import secs  # noqa: E402

MAX_VIDEOS = 250


def main(out: str, days: str, *queries: str) -> None:
    yt = _service()
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=int(days))).isoformat().replace("+00:00", "Z")
    how: dict[str, set] = {}
    for q in queries:
        for order in ("viewCount", "date"):
            r = yt.search().list(part="snippet", q=q, type="video", order=order, publishedAfter=after, relevanceLanguage="bn",
                                 videoDuration="medium", maxResults=50).execute()
            for i in r.get("items", []):
                how.setdefault(i["snippet"]["channelId"], set()).add(order)
    ids, rows = list(how), []
    chans = []
    for k in range(0, len(ids), 50):
        chans += yt.channels().list(part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50])).execute().get("items", [])
    for c in chans:
        n = int(c["statistics"].get("videoCount", 0))
        row = {"id": c["id"], "channel": c["snippet"]["title"], "created": c["snippet"]["publishedAt"][:10], "videos_n": n,
               "subs": int(c["statistics"].get("subscriberCount", 0)), "views": int(c["statistics"].get("viewCount", 0)),
               "found": sorted(how[c["id"]]), "videos": []}
        rows.append(row)
        if n > MAX_VIDEOS:
            continue
        vids, req = [], yt.playlistItems().list(part="contentDetails", maxResults=50,
                                                playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"])
        try:
            while req is not None:
                res = req.execute()
                vids += [i["contentDetails"]["videoId"] for i in res.get("items", [])]
                req = yt.playlistItems().list_next(req, res)
        except Exception as e:  # noqa: BLE001 - a channel without a public uploads list is skipped
            row["error"] = str(e)[:80]
            continue
        for k in range(0, len(vids), 50):
            for v in yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(vids[k:k + 50])).execute().get("items", []):
                if "duration" not in v["contentDetails"]:  # a planned or running live stream
                    continue
                row["videos"].append([v["snippet"]["publishedAt"][:16], int(v["statistics"].get("viewCount", 0)),
                                      secs(v["contentDetails"]["duration"]), v["id"], v["snippet"]["title"],
                                      int(v["statistics"].get("likeCount", 0))])
        row["videos"].sort()
        Path(out).write_text(json.dumps(rows, ensure_ascii=False))  # what is read so far survives a later failure
    Path(out).write_text(json.dumps(rows, ensure_ascii=False))
    print(len(rows), "channels,", sum(bool(r["videos"]) for r in rows), "read in full")


if __name__ == "__main__":
    main(*sys.argv[1:])
