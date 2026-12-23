"""Make sure every public video and Short of the channel carries the channel's own comment (owner, 23 Dec 2026).

    python tools/longform/ensure_comments.py          -> audit only: one line per upload
    python tools/longform/ensure_comments.py --post   -> also post the missing comments

Long video: its episode's youtube.comment (a warm question), or a general one. Short: "পুরো গল্প এখানে 👉" with the
link to its long video (from published.json). A Short whose long video is unknown gets the general question, never a
wrong link. Private and scheduled uploads are skipped: a comment cannot be posted before a video is public.
Quota: 1 unit to read a video's comments, 50 to post one.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "tools" / "longform"
sys.path.insert(0, str(ROOT))

GENERAL = "গল্পটা কেমন লাগলো? আপনার বাড়িতেও কি এমন কোনো গল্প শোনা যায়? কমেন্টে লিখে জানান 🙏"


def has_own_comment(yt, vid: str, chan: str) -> bool:
    req = yt.commentThreads().list(part="snippet", videoId=vid, maxResults=100, order="time")
    while req is not None:
        res = req.execute()
        for it in res.get("items", []):
            top = it["snippet"]["topLevelComment"]["snippet"]
            if top.get("authorChannelId", {}).get("value") == chan:
                return True
        req = yt.commentThreads().list_next(req, res)
    return False


def wanted_texts() -> dict:
    """video id -> the comment it should carry, from published.json and the episode files."""
    pub = json.loads((LF / "published.json").read_text())
    out = {}
    for name, v in pub.items():
        f = LF / "episodes" / f"{name}.json"
        ep = json.loads(f.read_text()) if f.exists() else {}
        q = (ep.get("youtube") or {}).get("comment") or GENERAL
        for vid, text in v.get("pending_comments", []):  # the exact text the build meant to post
            out[vid] = text
        if v.get("video"):
            out.setdefault(v["video"], q)
            for s in [v.get("short"), *v.get("extra_shorts", [])]:
                if s:
                    out.setdefault(s, f"পুরো গল্প এখানে 👉 https://youtu.be/{v['video']}")
    return out


def uploads(yt) -> tuple[str, list[dict]]:
    ch = yt.channels().list(part="id,contentDetails", mine=True).execute()["items"][0]
    pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, req = [], yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=50)
    while req is not None:
        res = req.execute()
        ids += [i["contentDetails"]["videoId"] for i in res.get("items", [])]
        req = yt.playlistItems().list_next(req, res)
    vids = []
    for k in range(0, len(ids), 50):
        vids += yt.videos().list(part="snippet,status", id=",".join(ids[k:k + 50])).execute().get("items", [])
    return ch["id"], vids


def main(post: bool) -> int:
    from bvg.upload import _service
    yt = _service()
    chan, vids = uploads(yt)
    want = wanted_texts()
    missing = posted = 0
    for v in vids:
        vid, st, title = v["id"], v["status"]["privacyStatus"], v["snippet"]["title"][:60]
        if st != "public":
            print(f"{vid}  {st:8}  skipped (not public)  {title}")
            continue
        if has_own_comment(yt, vid, chan):
            print(f"{vid}  public    ok                    {title}")
            continue
        missing += 1
        text = want.get(vid, GENERAL)
        if post:
            yt.commentThreads().insert(part="snippet", body={"snippet": {
                "videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()
            posted += 1
            print(f"{vid}  public    POSTED: {text[:50]}  {title}")
        else:
            print(f"{vid}  public    MISSING               {title}")
    print(f"{len(vids)} uploads, {missing} public without the channel's comment, {posted} posted")
    return 0


if __name__ == "__main__":
    sys.exit(main("--post" in sys.argv))
