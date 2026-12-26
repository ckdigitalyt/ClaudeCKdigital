"""Look ahead instead of copying late (owner, 26 Dec 2026): searches in any language and any past window, from a plan file.

    python tools/research/lead_search.py PLAN.json OUT.json [MAX_SEARCHES]

PLAN is a list of {"tag", "q", "lang", "after", "before"} (before optional), most important first; each costs 100 quota units.
Results carry the channel's subscribers, so a small channel's success (a strong theme) can be told from a big channel's reach.
What is read is saved after every search; the quota limit simply ends the run.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bvg.upload import _service  # noqa: E402
from yt_search import secs  # noqa: E402


def main(plan: str, out: str, most: str = "40") -> None:
    yt, rows, subs = _service(), [], {}
    for p in json.loads(Path(plan).read_text())[:int(most)]:
        kw = {"publishedBefore": p["before"] + "T00:00:00Z"} if p.get("before") else {}
        try:
            r = yt.search().list(part="id", q=p["q"], type="video", order=p.get("order", "viewCount"), relevanceLanguage=p["lang"],
                                 publishedAfter=p["after"] + "T00:00:00Z", videoDuration=p.get("dur", "medium"), maxResults=50, **kw).execute()
            ids = [i["id"]["videoId"] for i in r.get("items", [])]
            vids = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids)).execute().get("items", []) if ids else []
            new = sorted({v["snippet"]["channelId"] for v in vids} - set(subs))
            for k in range(0, len(new), 50):
                for c in yt.channels().list(part="snippet,statistics", id=",".join(new[k:k + 50])).execute().get("items", []):
                    subs[c["id"]] = [int(c["statistics"].get("subscriberCount", 0)), c["snippet"]["publishedAt"][:10], int(c["statistics"].get("videoCount", 0))]
        except Exception as e:  # noqa: BLE001 - usually the daily quota: keep what we have
            print("stopped at", p["tag"], str(e)[:160])
            break
        for v in vids:
            rows.append({"tag": p["tag"], "id": v["id"], "at": v["snippet"]["publishedAt"][:16], "title": v["snippet"]["title"],
                         "channel": v["snippet"]["channelTitle"], "ch": subs.get(v["snippet"]["channelId"], [0, "", 0]),
                         "lang": v["snippet"].get("defaultAudioLanguage", ""), "views": int(v["statistics"].get("viewCount", 0)),
                         "sec": secs(v["contentDetails"].get("duration", ""))})
        Path(out).write_text(json.dumps(rows, ensure_ascii=False))
        print(p["tag"], p["q"], len(vids))


if __name__ == "__main__":
    main(*sys.argv[1:])
