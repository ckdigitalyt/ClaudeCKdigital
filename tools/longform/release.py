"""Hold or release an episode's YouTube videos (owner, 20 Dec 2026: nothing goes public until the owner confirms).

    python tools/longform/release.py hold NAME                       # private, no scheduled time
    python tools/longform/release.py release NAME [--at 2026-12-21T19:00]   # IST; default the next 19:00
    python tools/longform/release.py delete NAME ID,ID,...          # delete replaced uploads (owner asked)
    python tools/longform/release.py facebook NAME [--at ...]       # only the Facebook Reels (release does them too)
    python tools/longform/release.py title NAME "new title"          # retitle the video (owner's choice)
    python tools/longform/release.py thumbnail NAME [a|b|c]         # set tools/longform/thumbs/NAME/thumb_X.jpg on the video

Facebook (owner, 20 Dec 2026: whenever a video goes public, post it on Facebook too): release posts the Short as a
Page Reel 30 minutes after the video, and each extra Short at its YouTube time, from the build's reel files in
output/longform/NAME (release.yml downloads the latest build artifact). A reel already recorded is not posted again.

Covers the episode's video, its Short and its extra Shorts as recorded in tools/longform/published.json.
release schedules the video at the time, the Short two hours later and the extras on the next two days
(daily.EXTRA_SLOTS); a time already past makes the video public now. Needs the YT_* secrets.
"""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

LF = Path(__file__).resolve().parent
sys.path.insert(0, str(LF.parents[1]))
sys.path.insert(0, str(LF))
IST = ZoneInfo("Asia/Kolkata")
KEEP = ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia")


def z(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def set_status(yt, vid: str, when: dt.datetime | None, public_now: bool = False) -> str:
    """when=None and not public_now: private with no scheduled time."""
    cur = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    st = {k: cur[k] for k in KEEP if k in cur}
    if public_now:
        st["privacyStatus"] = "public"
    else:
        st["privacyStatus"] = "private"
        if when:
            st["publishAt"] = z(when)
    yt.videos().update(part="status", body={"id": vid, "status": st}).execute()
    got = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    if not when and not public_now and got.get("publishAt"):
        # YouTube keeps a schedule when publishAt is left out or null (20 Dec 2026); a schedule only exists on a private
        # video, so a moment as unlisted (link-only, never listed or public) drops it, then back to private
        for priv in ("unlisted", "private"):
            yt.videos().update(part="status", body={"id": vid, "status": {**st, "privacyStatus": priv}}).execute()
        got = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    line = f"{vid}: {got['privacyStatus']}, publishAt={got.get('publishAt')}"
    print(line, flush=True)
    return line


def facebook_reels(name: str, v: dict, t: dt.datetime) -> None:
    """Page Reels for the released episode: the Short at t+30 min, the extras at their YouTube slots."""
    import facebook
    from daily import EXTRA_SLOTS
    if not facebook.available():
        print("facebook: no Page secrets, skipped", flush=True)
        return
    ep = json.loads((LF / "episodes" / f"{name}.json").read_text())
    out = LF.parents[1] / "output/longform" / name
    series = ep.get("series")
    jobs = [("fb_reel", out / "short.mp4", ep.get("short", {}).get("title") or v.get("title", ""), t + dt.timedelta(minutes=30))]
    for i, x in enumerate(ep.get("extra_shorts", [])[:len(EXTRA_SLOTS)]):
        days, hh, mm = EXTRA_SLOTS[i]
        jobs.append((f"fb_extra_{i + 1}", out / f"extra{i + 1}" / "short.mp4", x["title"],
                     dt.datetime.combine(t.date() + dt.timedelta(days=days), dt.time(hh, mm), IST)))
    for key, f, title, when in jobs:
        if v.get(key):
            print(f"facebook {key}: already posted ({v[key]})", flush=True)
            continue
        if not f.exists():
            print(f"facebook {key}: no reel file {f.relative_to(out.parent)} in the build, skipped", flush=True)
            continue
        try:
            rid = facebook.reel(f, facebook.caption(title, v["video"], series), int(when.timestamp()))
            v[key] = rid
            print(f"facebook {key}: reel {rid} for {when:%d %b %H:%M} IST", flush=True)
        except Exception as e:  # noqa: BLE001 - one failed reel must not stop the others
            print(f"facebook {key}: failed: {e}", flush=True)


def main(argv: list[str]) -> None:
    action, name = argv[0], argv[1]
    f = LF / "published.json"
    pub = json.loads(f.read_text())
    v = pub[name]
    from bvg.upload import _service
    yt = _service()
    shorts = [s for s in [v.get("short"), *v.get("extra_shorts", [])] if s]
    if action == "hold":
        for vid in [v["video"], *shorts]:
            set_status(yt, vid, None)
        v["held"] = True
        v.pop("release_at", None)
    elif action == "release":
        now = dt.datetime.now(IST)
        if "--at" in argv:
            t = dt.datetime.fromisoformat(argv[argv.index("--at") + 1]).replace(tzinfo=IST)
        else:
            t = now.replace(hour=19, minute=0, second=0, microsecond=0)
            if t <= now + dt.timedelta(minutes=20):
                t += dt.timedelta(days=1)
        soon = now + dt.timedelta(minutes=20)
        from daily import EXTRA_SLOTS
        plan = [(v["video"], t)]
        if v.get("short"):
            plan.append((v["short"], t + dt.timedelta(hours=2)))
        for i, sid in enumerate(v.get("extra_shorts", [])[:len(EXTRA_SLOTS)]):
            days, hh, mm = EXTRA_SLOTS[i]
            plan.append((sid, dt.datetime.combine(t.date() + dt.timedelta(days=days), dt.time(hh, mm), IST)))
        for vid, when in plan:
            set_status(yt, vid, when if when > soon else None, public_now=when <= soon)
        v["held"] = False
        v["release_at"] = t.isoformat()
        facebook_reels(name, v, t)
    elif action == "facebook":
        t = (dt.datetime.fromisoformat(argv[argv.index("--at") + 1]).replace(tzinfo=IST) if "--at" in argv
             else dt.datetime.fromisoformat(v["release_at"]))
        facebook_reels(name, v, t)
    elif action == "title":
        new = argv[2].strip()
        if not 10 <= len(new) <= 100:
            sys.exit(f"title must be 10-100 characters, got {len(new)}")
        sn = yt.videos().list(part="snippet", id=v["video"]).execute()["items"][0]["snippet"]
        old = sn["title"]
        sn["title"] = new
        keep = ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")
        yt.videos().update(part="snippet", body={"id": v["video"], "snippet": {k: sn[k] for k in keep if k in sn}}).execute()
        print(f"{v['video']}: title changed\n  from: {old}\n  to:   {new}", flush=True)
        v["title"] = new
    elif action == "thumbnail":
        from googleapiclient.http import MediaFileUpload
        pick = argv[2] if len(argv) > 2 and argv[2] in "abc" else "a"
        img = LF / "thumbs" / name / f"thumb_{pick}.jpg"
        yt.thumbnails().set(videoId=v["video"], media_body=MediaFileUpload(str(img), mimetype="image/jpeg")).execute()
        print(f"{v['video']}: thumbnail set to {img.name}", flush=True)
        v["thumbnail"] = pick
    elif action == "status":  # read back later: right after an update YouTube can still report the old status
        for vid in [v["video"], *shorts]:
            st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
            print(f"{vid}: {st['privacyStatus']}, publishAt={st.get('publishAt')}", flush=True)
        return
    elif action == "delete":
        # only private uploads that no episode still uses (owner, 20 Dec 2026: delete the incorrect paan versions)
        live = {x for e in pub.values() if isinstance(e, dict)
                for x in [e.get("video"), e.get("short"), *e.get("extra_shorts", [])] if x}
        gone = []
        for vid in argv[2].split(","):
            vid = vid.strip()
            if not vid or vid in live:
                print(f"{vid}: kept (in use)", flush=True)
                continue
            items = yt.videos().list(part="status,snippet", id=vid).execute().get("items", [])
            if not items:
                print(f"{vid}: not found (already deleted?)", flush=True)
                continue
            st, title = items[0]["status"]["privacyStatus"], items[0]["snippet"]["title"]
            if st != "private":
                print(f"{vid}: kept, it is {st}: {title}", flush=True)
                continue
            yt.videos().delete(id=vid).execute()
            gone.append(vid)
            print(f"{vid}: deleted ({title})", flush=True)
        v["deleted"] = sorted(set(v.get("deleted", [])) | set(gone))
    else:
        sys.exit(__doc__)
    f.write_text(json.dumps(pub, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
