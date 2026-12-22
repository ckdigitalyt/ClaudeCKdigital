"""Daily channel report + metadata operations (run by .github/workflows/channel-report.yml).

    python tools/longform/report.py            -> reports/YYYY-MM-DD.json and reports/latest.md
    python tools/longform/report.py --ops      -> also apply tools/longform/ops.json (title / thumbnail / tags
                                                   changes decided by the review), then mark them done

ops.json: [{"video": "ID", "title": "...", "thumbnail": "tools/longform/thumbs/NAME/thumb_b.jpg",
            "tags": [...], "why": "...", "done": false},
           {"reply_to": "COMMENT_THREAD_ID", "text": "warm Bengali reply", "done": false}]
Needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (the refresh token carries the yt-analytics scope).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "tools/longform"
REP = ROOT / "reports"
API = "https://www.googleapis.com/youtube/v3/"
YTA = "https://youtubeanalytics.googleapis.com/v2/reports"


def token() -> str:
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    r.raise_for_status()
    return r.json()["access_token"]


def iso_secs(d: str) -> int:
    import re
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0)
    return h * 3600 + mi * 60 + s


def collect(H: dict) -> dict:
    ch = requests.get(API + "channels", headers=H, params={"part": "statistics,contentDetails", "mine": "true"},
                      timeout=30).json()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while len(ids) < 200:
        r = requests.get(API + "playlistItems", headers=H, timeout=30, params={
            "part": "contentDetails", "playlistId": uploads, "maxResults": 50, **({"pageToken": page} if page else {})}).json()
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        page = r.get("nextPageToken")
        if not page:
            break
    vids = []
    for k in range(0, len(ids), 50):
        r = requests.get(API + "videos", headers=H, timeout=30, params={
            "part": "snippet,statistics,status,contentDetails", "id": ",".join(ids[k:k + 50])}).json()
        for v in r.get("items", []):
            st, sn = v["statistics"], v["snippet"]
            vids.append({"id": v["id"], "title": sn["title"], "published": sn["publishedAt"],
                         "privacy": v["status"]["privacyStatus"], "publishAt": v["status"].get("publishAt"),
                         "secs": iso_secs(v["contentDetails"]["duration"]),
                         "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)),
                         "comments": int(st.get("commentCount", 0))})
    today = dt.date.today()
    an = {}
    try:  # per-video analytics over the channel's life (data lags 1-2 days)
        r = requests.get(YTA, headers=H, timeout=60, params={
            "ids": "channel==MINE", "startDate": "2026-01-01", "endDate": today.isoformat(),
            "metrics": "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained",
            "dimensions": "video", "sort": "-views", "maxResults": 200}).json()
        for row in r.get("rows", []):
            an[row[0]] = dict(zip(["a_views", "minutes", "avg_dur", "avg_pct", "subs"], row[1:]))
        daily = requests.get(YTA, headers=H, timeout=60, params={
            "ids": "channel==MINE", "startDate": (today - dt.timedelta(days=28)).isoformat(),
            "endDate": today.isoformat(), "metrics": "views,estimatedMinutesWatched,subscribersGained",
            "dimensions": "day", "sort": "day"}).json().get("rows", [])
        src = requests.get(YTA, headers=H, timeout=60, params={
            "ids": "channel==MINE", "startDate": (today - dt.timedelta(days=28)).isoformat(),
            "endDate": today.isoformat(), "metrics": "views", "dimensions": "insightTrafficSourceType",
            "sort": "-views"}).json().get("rows", [])
    except Exception as e:  # noqa: BLE001
        daily, src = [], []
        print("analytics unavailable:", e)
    for v in vids:
        v.update(an.get(v["id"], {}))
    try:
        for vid, x in reach(H).items():
            for v in vids:
                if v["id"] == vid:
                    v.update(x)
    except Exception as e:  # noqa: BLE001
        print("reach unavailable:", e)
    for v in vids:  # where viewers leave: share of viewers still watching at each point (the key growth signal)
        if v["privacy"] != "public" or not v.get("a_views"):
            continue
        try:
            rows = requests.get(YTA, headers=H, timeout=60, params={
                "ids": "channel==MINE", "startDate": "2026-01-01", "endDate": today.isoformat(),
                "metrics": "audienceWatchRatio", "dimensions": "elapsedVideoTimeRatio",
                "filters": f"video=={v['id']}"}).json().get("rows", [])
            curve = {round(r[0], 2): r[1] for r in rows}
            v["kept"] = {f"{int(x * 100)}%": round(curve[x], 2) for x in (0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 0.9)
                         if x in curve}
            src = requests.get(YTA, headers=H, timeout=60, params={
                "ids": "channel==MINE", "startDate": "2026-01-01", "endDate": today.isoformat(),
                "metrics": "views,averageViewPercentage", "dimensions": "insightTrafficSourceType",
                "filters": f"video=={v['id']}", "sort": "-views"}).json().get("rows", [])
            v["sources"] = {r[0]: [r[1], round(r[2])] for r in src}
        except Exception as e:  # noqa: BLE001
            print("retention unavailable for", v["id"], e)
    me = ch["id"]
    comments = []
    try:  # recent viewer comments, so the review can answer them (replies raise engagement and loyalty)
        r = requests.get(API + "commentThreads", headers=H, timeout=30, params={
            "part": "snippet,replies", "allThreadsRelatedToChannelId": me, "maxResults": 50, "order": "time"}).json()
        for t in r.get("items", []):
            top = t["snippet"]["topLevelComment"]["snippet"]
            if top.get("authorChannelId", {}).get("value") == me:
                continue
            replied = any(c["snippet"].get("authorChannelId", {}).get("value") == me
                          for c in t.get("replies", {}).get("comments", []))
            comments.append({"thread": t["id"], "video": t["snippet"]["videoId"], "author": top["authorDisplayName"],
                             "text": top["textOriginal"][:500], "at": top["publishedAt"], "replied": replied,
                             "likes": top.get("likeCount", 0)})
    except Exception as e:  # noqa: BLE001
        print("comments unavailable:", e)
    return {"date": today.isoformat(), "channel": {k: int(v) for k, v in ch["statistics"].items()
                                                    if k in ("subscriberCount", "viewCount", "videoCount")},
            "videos": vids, "daily": daily, "traffic_sources_28d": src, "comments": comments}


REACH = "https://youtubereporting.googleapis.com/v1/"


def reach(H: dict) -> dict:
    """Thumbnail impressions and click-through per video from the YouTube Reporting API (channel_reach_basic_a1).
    The job is created on the first run; YouTube then writes one daily file, the first within about two days."""
    import csv
    import io
    jobs = requests.get(REACH + "jobs", headers=H, timeout=30).json()
    if "error" in jobs:
        print("reach unavailable:", jobs["error"].get("message"))
        return {}
    job = next((j for j in jobs.get("jobs", []) if j["reportTypeId"] == "channel_reach_basic_a1"), None)
    if not job:
        job = requests.post(REACH + "jobs", headers=H, timeout=30,
                            json={"reportTypeId": "channel_reach_basic_a1", "name": "golpojanla reach"}).json()
        print("reach job created:", job.get("id") or job)
        return {}
    out, page = {}, None
    while True:
        r = requests.get(REACH + f"jobs/{job['id']}/reports", headers=H, timeout=30,
                         params={"pageToken": page} if page else {}).json()
        for rep in r.get("reports", []):
            txt = requests.get(rep["downloadUrl"], headers=H, timeout=60).text
            for row in csv.DictReader(io.StringIO(txt)):
                v = out.setdefault(row["video_id"], {"impr": 0, "clicks": 0.0})
                n = int(float(row.get("video_thumbnail_impressions") or 0))
                v["impr"] += n
                v["clicks"] += n * float(row.get("video_thumbnail_impressions_ctr") or 0)
        page = r.get("nextPageToken")
        if not page:
            break
    return {k: {"impr": v["impr"], "ctr": round(100 * v["clicks"] / v["impr"], 1) if v["impr"] else None}
            for k, v in out.items()}


def markdown(rep: dict) -> str:
    c = rep["channel"]
    out = [f"# গল্পজানলা report {rep['date']}", "",
           f"Subscribers **{c.get('subscriberCount')}**, total views **{c.get('viewCount')}**, "
           f"videos {c.get('videoCount')}", ""]
    if rep["daily"]:
        out += ["## Last 28 days by day (views, minutes, subs gained)", "",
                " ".join(f"{d[0][5:]}:{d[1]}" for d in rep["daily"]), ""]
    if rep["traffic_sources_28d"]:
        out += ["## Traffic sources, 28 days", "", ", ".join(f"{s[0]} {s[1]}" for s in rep["traffic_sources_28d"]), ""]
    for kind, test in (("Long videos", lambda v: v["secs"] > 180), ("Shorts", lambda v: v["secs"] <= 180)):
        rows = sorted([v for v in rep["videos"] if test(v)], key=lambda v: v["published"], reverse=True)
        out += [f"## {kind}", "", "| published | views | impr | CTR % | avg % | avg s | subs | likes | cmts | status | title |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for v in rows:
            out.append(f"| {v['published'][:10]} | {v['views']} | {v.get('impr', '')} | {v.get('ctr') or ''} | "
                       f"{v.get('avg_pct', '')} | {v.get('avg_dur', '')} | "
                       f"{v.get('subs', '')} | {v['likes']} | {v['comments']} | {v['privacy']} | "
                       f"[{v['title'][:60]}](https://youtu.be/{v['id']}) |")
        out.append("")
    kept = [v for v in rep["videos"] if v.get("kept")]
    if kept:
        out += ["## Retention: share of starting viewers still watching (1.0 = all)", "",
                "| video | secs | " + " | ".join(("1%", "5%", "10%", "20%", "30%", "50%", "75%", "90%")) + " | sources (views, avg %) |",
                "|---|---|" + "---|" * 9]
        for v in sorted(kept, key=lambda v: v["published"], reverse=True):
            out.append(f"| [{v['title'][:30]}](https://youtu.be/{v['id']}) | {v['secs']} | "
                       + " | ".join(str(v["kept"].get(k, "")) for k in ("1%", "5%", "10%", "20%", "30%", "50%", "75%", "90%"))
                       + " | " + ", ".join(f"{k} {a[0]} ({a[1]}%)" for k, a in v.get("sources", {}).items()) + " |")
        out.append("")
    todo = [c for c in rep.get("comments", []) if not c["replied"]]
    out += ["## Viewer comments without a reply from the channel", ""]
    out += [f"- `{c['thread']}` on {c['video']} by {c['author']} ({c['at'][:10]}): {c['text'][:200]}" for c in todo] or ["(none)"]
    return "\n".join(out) + "\n"


def competitors(H: dict) -> str:
    """Latest uploads of the fast-growing Bengali story channels in tools/longform/channel.json "competitors",
    with views per day, so each review can see which titles, topics and thumbnails are winning right now."""
    ids = json.loads((LF / "channel.json").read_text()).get("competitors", [])
    out = [f"# Competitor watch {dt.date.today().isoformat()}", "",
           "Views per day since publishing; ★ = more than twice the channel's median. Thumbnails: open the links.", ""]
    now = dt.datetime.now(dt.timezone.utc)
    for cid in ids:
        try:
            ch = requests.get(API + "channels", headers=H, timeout=30, params={
                "part": "snippet,statistics,contentDetails", "id": cid}).json()["items"][0]
            up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
            items = requests.get(API + "playlistItems", headers=H, timeout=30, params={
                "part": "contentDetails", "playlistId": up, "maxResults": 20}).json()["items"]
            vs = requests.get(API + "videos", headers=H, timeout=30, params={
                "part": "snippet,statistics,contentDetails",
                "id": ",".join(i["contentDetails"]["videoId"] for i in items)}).json()["items"]
            rows = []
            for v in vs:
                age = max(0.5, (now - dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")))
                          .total_seconds() / 86400)
                rows.append((v["snippet"]["publishedAt"][:10], int(v["statistics"].get("viewCount", 0)) / age,
                             int(v["statistics"].get("viewCount", 0)), iso_secs(v["contentDetails"]["duration"]),
                             v["snippet"]["title"], v["id"]))
            med = sorted(r[1] for r in rows)[len(rows) // 2] if rows else 0
            st = ch["statistics"]
            out += [f"## {ch['snippet']['title']} — {st.get('subscriberCount')} subs, {st.get('viewCount')} views", "",
                    "| published | views/day | views | length | title |", "|---|---|---|---|---|"]
            for r in sorted(rows, reverse=True):
                star = " ★" if med and r[1] > 2 * med else ""
                out.append(f"| {r[0]} | {r[1]:.0f}{star} | {r[2]} | {r[3] // 60}:{r[3] % 60:02d} | "
                           f"[{r[4][:90].replace('|', '/')}](https://youtu.be/{r[5]}) |")
            out.append("")
        except Exception as e:  # noqa: BLE001
            out += [f"## {cid}: unavailable ({str(e)[:100]})", ""]
    return "\n".join(out) + "\n"


def apply_ops(H: dict) -> None:
    f = LF / "ops.json"
    if not f.exists():
        return
    ops = json.loads(f.read_text())
    for op in ops:
        if op.get("done"):
            continue
        try:
            if op.get("reply_to"):
                r = requests.post(API + "comments", headers=H, params={"part": "snippet"}, timeout=30,
                                  json={"snippet": {"parentId": op["reply_to"], "textOriginal": op["text"]}})
                r.raise_for_status()
                op["done"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
                print("reply posted:", op["reply_to"])
                continue
            vid = op["video"]
            if op.get("title") or op.get("tags"):
                sn = requests.get(API + "videos", headers=H, params={"part": "snippet", "id": vid},
                                  timeout=30).json()["items"][0]["snippet"]
                keep = {k: sn[k] for k in ("title", "description", "tags", "categoryId", "defaultLanguage",
                                           "defaultAudioLanguage") if k in sn}
                keep.update({k: op[k] for k in ("title", "tags") if op.get(k)})
                r = requests.put(API + "videos", headers=H, params={"part": "snippet"},
                                 json={"id": vid, "snippet": keep}, timeout=30)
                r.raise_for_status()
            if op.get("thumbnail"):
                r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set", headers={
                    **H, "Content-Type": "image/jpeg"}, params={"videoId": vid},
                    data=(ROOT / op["thumbnail"]).read_bytes(), timeout=60)
                r.raise_for_status()
            op["done"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
            print("op applied:", op)
        except Exception as e:  # noqa: BLE001
            op["error"] = str(e)[:300]
            print("op failed:", op)
    f.write_text(json.dumps(ops, ensure_ascii=False, indent=1) + "\n")


def main():
    H = {"Authorization": "Bearer " + token()}
    if "--ops" in sys.argv:
        apply_ops(H)
    rep = collect(H)
    REP.mkdir(exist_ok=True)
    (REP / f"{rep['date']}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    (REP / "latest.md").write_text(markdown(rep))
    try:
        (REP / "competitors.md").write_text(competitors(H))
    except Exception as e:  # noqa: BLE001
        print("competitor watch failed:", e)
    print(markdown(rep)[:3000])


if __name__ == "__main__":
    main()
