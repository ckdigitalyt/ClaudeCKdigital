"""The channel's three playlists, one per lane (owner, 23 Dec 2026): ghost stories, Bengali food history, Bengal history.

    python tools/longform/playlists.py           -> show what would change
    python tools/longform/playlists.py --apply   -> create/rename the playlists and add every public long video

An episode's lane: its "lane" field, else "bhoot" for series bhoot, "food" when its title carries "Food History",
else "history". Playlist ids are kept in channel.json "lane_playlists". Videos are added strongest first (most
views), so a viewer who opens the playlist starts with the video that holds people best. Shorts are not added.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "tools" / "longform"
sys.path.insert(0, str(ROOT))

# Names: the Bengali words viewers search first (ভূতের গল্প, বাঙালির খাবারের ইতিহাস, বাংলার ইতিহাস are the phrases
# the biggest videos in each niche use), then the romanised/English search phrase. Descriptions carry more keywords.
PLAYLISTS = {
    "bhoot": {
        "title": "ভূতের গল্প | গ্রামবাংলার রাতের ভয়ের গল্প | Bhuter Golpo",
        "description": "গ্রামবাংলার লোককথার ভূতের গল্প, ঠাকুমা-দিদিমার মুখে শোনা: নিশির ডাক, কানাভুলো, মেছোভূত, "
                       "শাঁকচুন্নি, স্কন্ধকাটা, বোবায় ধরা। প্রতিটা গল্প আলাদা, আঁকা ছবিতে আর গল্পের সুরে। "
                       "Bengali horror stories, Bhuter Golpo, Bangla bhuter golpo for the whole family.",
    },
    "food": {
        "title": "বাঙালির খাবারের ইতিহাস | সেকালের ভোজ আর রান্না | Bengali Food History",
        "description": "সেকালের বাঙালি কী খেত, কেন খেত: বিয়ের ভোজ, পান, মিষ্টি, পিঠেপুলি, রান্নাঘরের গল্প। "
                       "একটা পরিবারের গল্পে বাঙালির খাবারের ইতিহাস, কোনটা নথিতে আছে আর কোনটা শোনা কথা, তা বলে। "
                       "Bengali food history stories.",
    },
    "history": {
        "title": "বাংলার ইতিহাস | সেকালের বাঙালির জীবনের গল্প | Bengali History Stories",
        "description": "সেকালের বাংলা আর বাঙালির জীবন: বিয়ে, চাকরি, যাত্রাপথ, পেশা আর পরিবার, সত্যি রীতিনীতির ওপর গড়া গল্পে। "
                       "Bengali history stories of old Bengal.",
    },
}


def lane(ep: dict) -> str:
    if ep.get("lane"):
        return ep["lane"]
    if ep.get("series") == "bhoot":
        return "bhoot"
    return "food" if "food history" in (ep.get("youtube") or {}).get("title", "").lower() else "history"


def main(apply: bool) -> int:
    from bvg.upload import _service
    yt = _service()
    cf = LF / "channel.json"
    chan = json.loads(cf.read_text())
    ids = chan.setdefault("lane_playlists", {})
    mine, req = {}, yt.playlists().list(part="snippet,status", mine=True, maxResults=50)
    while req is not None:
        res = req.execute()
        mine.update({p["id"]: p for p in res.get("items", [])})
        req = yt.playlists().list_next(req, res)
    print("existing playlists:", *[f"{k} [{p['status']['privacyStatus']}] {p['snippet']['title']}"
                                   for k, p in mine.items()], sep="\n  ")
    old_series = chan.get("series_playlists") or {}
    for key, want in PLAYLISTS.items():
        pid = ids.get(key)
        if pid not in mine:  # reuse the old bhoot / sekal playlist when it exists, else find by title
            pid = (old_series.get("bhoot") if key == "bhoot" else old_series.get("sekal") if key == "history" else None)
            pid = pid if pid in mine else next((k for k, p in mine.items() if p["snippet"]["title"] == want["title"]),
                                               None)
        body = {"snippet": {"title": want["title"], "description": want["description"], "defaultLanguage": "bn"},
                "status": {"privacyStatus": "public"}}
        if pid:
            print(f"{key}: update {pid} -> {want['title']}")
            if apply:
                yt.playlists().update(part="snippet,status", body={"id": pid, **body}).execute()
        else:
            print(f"{key}: create {want['title']}")
            if apply:
                pid = yt.playlists().insert(part="snippet,status", body=body).execute()["id"]
        if pid:
            ids[key] = pid

    pub = json.loads((LF / "published.json").read_text())
    vids = [v["video"] for v in pub.values() if isinstance(v, dict) and v.get("video")]
    info = {}
    for k in range(0, len(vids), 50):
        for it in yt.videos().list(part="status,statistics", id=",".join(vids[k:k + 50])).execute().get("items", []):
            info[it["id"]] = (it["status"]["privacyStatus"], int(it["statistics"].get("viewCount", 0)))
    by_lane: dict[str, list] = {k: [] for k in PLAYLISTS}
    for name, v in pub.items():
        f = LF / "episodes" / f"{name}.json"
        ep = json.loads(f.read_text()) if f.exists() else {}
        vid = v.get("video") if isinstance(v, dict) else None
        if vid and info.get(vid, ("",))[0] == "public":
            by_lane[lane(ep)].append((info[vid][1], vid, name))
    for key, items in by_lane.items():
        pid = ids.get(key)
        have = set()
        other = {vid for k2, its in by_lane.items() if k2 != key for _, vid, _ in its}
        if pid and pid in mine:
            req = yt.playlistItems().list(part="contentDetails", playlistId=pid, maxResults=50)
            while req is not None:
                res = req.execute()
                for i in res.get("items", []):
                    vid = i["contentDetails"]["videoId"]
                    have.add(vid)
                    if vid in other:  # e.g. a food video left in the old sekal (now history) playlist
                        print(f"  {key}: remove {vid} (another lane)")
                        if apply:
                            yt.playlistItems().delete(id=i["id"]).execute()
                req = yt.playlistItems().list_next(req, res)
        for views, vid, name in sorted(items, reverse=True):
            if vid in have:
                print(f"  {key}: {name} ({vid}) already in")
                continue
            print(f"  {key}: add {name} ({vid}, {views} views)")
            if apply and pid:
                yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
    if apply:
        cf.write_text(json.dumps(chan, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
