"""Make sure every public video and Short of the channel carries the channel's own comment (owner, 23 Dec 2026).

    python tools/longform/ensure_comments.py          -> audit only: one line per upload
    python tools/longform/ensure_comments.py --post   -> also post the missing comments

Long video: its episode's youtube.comment (a warm question), or a general one. Short: "পুরো গল্প এখানে 👉" with the
link to its long video (from published.json). A Short whose long video is unknown gets the general question, never a
wrong link. Private and scheduled uploads are skipped: a comment cannot be posted before a video is public.
It replaces the old waiting-comments step: one job posts, so no video gets the same comment twice (on 23 Dec two
jobs in a row did, because a fresh comment takes a while to show in the API). Quota: 1 unit to read a video's comments, 50 to post one.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "tools" / "longform"
sys.path.insert(0, str(ROOT))

GENERAL = "গল্পটা কেমন লাগলো? আপনার বাড়িতেও কি এমন কোনো গল্প শোনা যায়? কমেন্টে লিখে জানান 🙏"


def own_comments(yt, vid: str, chan: str) -> list[tuple[str, str, str]]:
    """The channel's own top-level comments on a video: (comment id, published time, text), oldest first."""
    out, req = [], yt.commentThreads().list(part="snippet", videoId=vid, maxResults=100, order="time")
    while req is not None:
        res = req.execute()
        for it in res.get("items", []):
            top = it["snippet"]["topLevelComment"]
            sn = top["snippet"]
            if sn.get("authorChannelId", {}).get("value") == chan:
                out.append((top["id"], sn.get("publishedAt", ""), sn.get("textOriginal") or sn.get("textDisplay", "")))
        req = yt.commentThreads().list_next(req, res)
    return sorted(out, key=lambda c: c[1])


def has_own_comment(yt, vid: str, chan: str) -> bool:
    return bool(own_comments(yt, vid, chan))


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
    missing = posted = removed = 0
    done = set()
    for v in vids:
        vid, st, title = v["id"], v["status"]["privacyStatus"], v["snippet"]["title"][:60]
        if st != "public":
            print(f"{vid}  {st:8}  skipped (not public)  {title}")
            continue
        mine = own_comments(yt, vid, chan)
        if mine:
            seen = set()
            for cid, _, text in mine:  # the same comment twice (two jobs posted it): keep the oldest
                if text in seen and post:
                    yt.comments().delete(id=cid).execute()
                    removed += 1
                    print(f"{vid}  public    removed a duplicate comment  {title}")
                seen.add(text)
            done.add(vid)
            print(f"{vid}  public    ok                    {title}")
            continue
        missing += 1
        text = want.get(vid, GENERAL)
        if post:
            yt.commentThreads().insert(part="snippet", body={"snippet": {
                "videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()
            posted += 1
            done.add(vid)
            print(f"{vid}  public    POSTED: {text[:50]}  {title}")
        else:
            print(f"{vid}  public    MISSING               {title}")
    if post:  # what is now on a video no longer waits in published.json
        f = LF / "published.json"
        pub = json.loads(f.read_text())
        for v in pub.values():
            left = [c for c in v.get("pending_comments", []) if c[0] not in done]
            if left:
                v["pending_comments"] = left
            else:
                v.pop("pending_comments", None)
        f.write_text(json.dumps(pub, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(vids)} uploads, {missing} public without the channel's comment, {posted} posted, "
          f"{removed} duplicates removed")
    return 0


if __name__ == "__main__":
    sys.exit(main("--post" in sys.argv))
