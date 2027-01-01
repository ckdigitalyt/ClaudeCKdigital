"""Daily long-form run: next episode from the queue -> images -> voice -> render -> thumbnail -> YouTube.

    python tools/longform/daily.py [--episode NAME] [--no-upload]

Queue: tools/longform/queue.txt (episode names, one per line, in order); each has
tools/longform/episodes/NAME.json and NAME_thumb.json. Published episodes are recorded in
tools/longform/published.json, so each runs once. Images are made with Cloudflare Workers AI (free:
about 58 images a day); an 8-9 minute episode paints 40-46 and reuses them for its other shots.
After the video, the episode's vertical teaser (short.mp4) is uploaded as a Short that links to it.
"""
from __future__ import annotations

import datetime as dt
import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
LF = ROOT / "tools/longform"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("daily")
# owner, 20 Dec 2026: nothing goes public until the owner confirms. Uploads stay private with no scheduled time and
# no Facebook reels; release.yml (tools/longform/release.py) schedules an episode once the owner says so.
AUTO_PUBLISH = __import__("os").environ.get("LONGFORM_AUTO_PUBLISH") == "1"


def ist_today() -> str:
    """Today's date in India: the runner's clock is UTC, and next_episode counts days in IST."""
    from zoneinfo import ZoneInfo
    return dt.datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()


def approved() -> set[str]:
    """Episodes whose pictures passed the full-size review (tools/longform/approved.txt, one name a line)."""
    f = LF / "approved.txt"
    return {w for line in f.read_text().splitlines() if not line.startswith("#") for w in line.split()} if f.exists() else set()


def owner_ok() -> set[str]:
    """Episodes the owner said to make (tools/longform/owner_ok.txt). The automatic jobs paint, voice and build only
    these: the owner approves every next video, and greenlit.txt is only our own review (owner, 24 Dec 2026)."""
    f = LF / "owner_ok.txt"
    return {ln.split("|")[0].strip() for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#")} \
        if f.exists() else set()


def next_episode(approved_only: bool = False) -> str | None:
    """The next queued, unpublished episode. With approved_only (the scheduled build), only one whose pictures
    passed review: an unreviewed episode is never built and uploaded on its own (owner, 21 Dec 2026)."""
    done = json.loads((LF / "published.json").read_text()) if (LF / "published.json").exists() else {}
    from zoneinfo import ZoneInfo
    today = dt.datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    if any(v.get("date") == today for v in done.values()):  # one long story a day (and the day's image quota)
        return None
    for name in (LF / "queue.txt").read_text().split():
        if name not in done and (LF / "episodes" / f"{name}.json").exists():
            if name not in owner_ok():
                return None  # waits for the owner; never jumps the queue
            return name if not approved_only or name in approved() else None
    return None


def next_after(name: str) -> str | None:
    """The queued, unpublished episode after NAME: its pictures are painted a day ahead (image buffer)."""
    done = json.loads((LF / "published.json").read_text()) if (LF / "published.json").exists() else {}
    q = (LF / "queue.txt").read_text().split()
    later = q[q.index(name) + 1:] if name in q else q
    return next((n for n in later if n not in done and n != name and n in owner_ok() and (LF / "episodes" / f"{n}.json").exists()), None)


def prepaint(name: str) -> None:
    """Spend what is left of today's free image allowance on the next episode, so a short day never stops a
    release (missing pictures are simply finished tomorrow)."""
    nxt = next_after(name)
    if not nxt:
        return
    ep_file = LF / "episodes" / f"{nxt}.json"
    img_dir = ROOT / json.loads(ep_file.read_text())["img_dir"]
    log.info("painting ahead for the next episode: %s", nxt)
    subprocess.run([sys.executable, str(LF / "images_cf.py"), str(ep_file), str(img_dir)], check=False)


def new_episode() -> str | None:
    """Queue empty: write one with the LLM from the next unused line of topics.txt ("name | topic")."""
    from write_episode import write
    queued = set((LF / "queue.txt").read_text().split())
    for line in (LF / "topics.txt").read_text().splitlines():
        if "|" not in line or line.lstrip().startswith("#"):
            continue
        name, topic = (x.strip() for x in line.split("|", 1))
        if name in queued:
            continue
        write(topic, name)
        with open(LF / "queue.txt", "a") as f:
            f.write(f"\n{name}")
        return name
    return None


def make_thumbnails(name: str, out: Path) -> None:
    """Thumbnails A, B, C (out/thumbs); A goes up with the video, B and C wait in out/packaging.md for a
    Test & compare in YouTube Studio (it picks the winner by watch time; the API cannot start one)."""
    spec_file = LF / "episodes" / f"{name}_thumb.json"
    spec = json.loads(spec_file.read_text())
    if "variants" in spec:  # drop variants whose painting failed
        spec["variants"] = [v for v in spec["variants"] if (ROOT / v["art"]).exists()]
        if not spec["variants"]:
            sys.exit("no thumbnail painting was generated; re-run tomorrow")
        spec_file = out / "thumb_spec.json"
        spec_file.write_text(json.dumps(spec, ensure_ascii=False))
    subprocess.run([sys.executable, str(LF / "thumbnail.py"), str(spec_file), str(out / "thumbs")], check=True)
    shutil.copy(out / "thumbs" / "thumb_a.jpg", out / "thumbnail.jpg")
    keep = LF / "thumbs" / name  # kept in the repo so the review can swap thumbnails later (ops.json)
    keep.mkdir(parents=True, exist_ok=True)
    for t in (out / "thumbs").glob("thumb_*.jpg"):
        shutil.copy(t, keep / t.name)
    notes = ["# Packaging variants (YouTube Studio > video > Test & compare: title and thumbnail)", ""]
    for i, v in enumerate(spec.get("variants", [])):
        notes.append(f"{'ABC'[i]}: {v.get('title', '(video title)')}  ->  thumbs/thumb_{'abc'[i]}.jpg")
    (out / "packaging.md").write_text("\n".join(notes) + "\n")


PENDING: list = []  # comments YouTube refused because the video is still scheduled (private)


def comment(vid: str, text: str) -> bool:
    try:
        from bvg.upload import _service
        _service().commentThreads().insert(part="snippet", body={"snippet": {
            "videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()
        return True
    except Exception as e:  # noqa: BLE001 - a comment is optional; retried by --post-comments once public
        log.warning("could not post the comment yet: %s", e)
        PENDING.append([vid, text])
        return False


def delete_replaced(old: dict, keep: set) -> list:
    """Owner, 21 Dec 2026: a rebuilt episode's earlier upload and its Shorts are deleted, but only while private
    (a video anyone could already see is never deleted) and never one the new upload uses."""
    from bvg.upload import _service
    yt, gone = _service(), []
    for vid in [old.get("video"), old.get("short"), *old.get("extra_shorts", [])]:
        if not vid or vid in keep:
            continue
        try:
            items = yt.videos().list(part="status", id=vid).execute().get("items", [])
            if not items:
                continue
            if items[0]["status"]["privacyStatus"] != "private":
                log.warning("kept the replaced upload %s: it is %s", vid, items[0]["status"]["privacyStatus"])
                continue
            yt.videos().delete(id=vid).execute()
            gone.append(vid)
            log.info("deleted the replaced private upload %s", vid)
        except Exception as e:  # noqa: BLE001 - a leftover private copy is harmless
            log.warning("could not delete the replaced upload %s: %s", vid, e)
    return gone


def post_pending_comments() -> None:
    """Evening run: post the comments that waited for their videos to go public."""
    from bvg.upload import _service
    from ensure_comments import has_own_comment
    f = LF / "published.json"
    pub = json.loads(f.read_text()) if f.exists() else {}
    chan = _service().channels().list(part="id", mine=True).execute()["items"][0]["id"]
    for name, v in pub.items():
        left = []
        for vid, text in v.get("pending_comments", []):
            st = _service().videos().list(part="status", id=vid).execute().get("items", [])
            public = bool(st) and st[0]["status"]["privacyStatus"] == "public"
            if public and has_own_comment(_service(), vid, chan):  # already there (ensure_comments.py): no twin
                continue
            if public and comment(vid, text):
                log.info("comment posted on %s", vid)
            else:
                left.append([vid, text])
        PENDING.clear()
        if left:
            v["pending_comments"] = left
        else:
            v.pop("pending_comments", None)
    f.write_text(json.dumps(pub, ensure_ascii=False, indent=2) + "\n")


def upload_short(name: str, out: Path, vid: str, meta: dict, cfg) -> str | None:
    """The episode's teaser as a Short, public two hours after the video (so its link works), linking to it."""
    ep = json.loads((LF / "episodes" / f"{name}.json").read_text())
    if not (out / "short.mp4").exists() or not ep.get("short"):
        return None
    from bvg.upload import upload
    title = ep["short"]["title"]
    tags = [t for t in meta["tags"] if len(t) < 30][:12]
    desc = (f"পুরো গল্পটা দেখুন 👉 https://youtu.be/{vid}\n\n{meta['title']}\n\n"
            f"আরও গল্প শুনতে গল্পজানলা সাবস্ক্রাইব করুন 🔔\n#shorts #গল্পজানলা "
            + ("#ভূতের_গল্প #bhutergolpo" if ep.get("series") == "bhoot" else "#সেকালের_গল্প #banglagolpo"))
    c2 = json.loads(json.dumps(cfg))
    if AUTO_PUBLISH:
        c2["youtube"]["publish_hour_local"] = int(cfg["youtube"].get("publish_hour_local") or 19) + 2
    try:
        sid = upload(out / "short.mp4", out / "thumbnail.jpg", {"title": title[:100], "description": desc,
                                                                 "tags": tags}, c2)
        log.info("short https://youtube.com/shorts/%s", sid)
        comment(sid, f"পুরো গল্প এখানে 👉 https://youtu.be/{vid}")
        return sid
    except Exception as e:  # noqa: BLE001 - the long video is already up
        log.warning("short upload failed: %s", e)
        return None


def fb_reel(video: Path, title: str, vid: str, series: str | None, when) -> str | None:
    """The same Short as a Facebook Page Reel, scheduled for when (after the full video is public)."""
    try:
        import facebook
        rid = facebook.reel(video, facebook.caption(title, vid, series), int(when.timestamp()))
        if rid:
            log.info("facebook reel %s scheduled for %s", rid, when)
        return rid
    except Exception as e:  # noqa: BLE001 - Facebook is optional
        log.warning("facebook reel failed: %s", e)
        return None


EXTRA_SLOTS = [(1, 10, 0), (2, 15, 30)]  # extra Short n: (days after the episode, hour, minute IST)


FB_EXTRA: list = []


def upload_extra_shorts(name: str, out: Path, vid: str, meta: dict, cfg) -> list:
    """More Shorts from other cliffhanger moments of the same episode (ep["extra_shorts"]), public on the
    following days so the channel posts every day; each links to the full video."""
    ep = json.loads((LF / "episodes" / f"{name}.json").read_text())
    from zoneinfo import ZoneInfo
    from bvg.upload import upload
    tz = ZoneInfo("Asia/Kolkata")
    today = dt.datetime.now(tz).date()
    tag = "#ভূতের_গল্প #bhutergolpo" if ep.get("series") == "bhoot" else "#সেকালের_গল্প #banglagolpo"
    ids = []
    for i, x in enumerate(ep.get("extra_shorts", [])[:len(EXTRA_SLOTS)]):
        days, hh, mm = EXTRA_SLOTS[i]
        when = dt.datetime.combine(today + dt.timedelta(days=days), dt.time(hh, mm), tz)
        try:
            o = out / f"extra{i + 1}"
            subprocess.run([sys.executable, str(LF / "extra_short.py"), name, ",".join(map(str, x["scenes"])),
                            x["title"], str(o)], check=True)
            c2 = json.loads(json.dumps(cfg))
            if AUTO_PUBLISH:
                c2["youtube"]["publish_at"] = when.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")
            desc = (f"পুরো গল্পটা দেখুন 👉 https://youtu.be/{vid}\n\n{meta['title']}\n\n"
                    f"আরও গল্প শুনতে গল্পজানলা সাবস্ক্রাইব করুন 🔔\n#shorts #গল্পজানলা {tag}")
            sid = upload(o / "short.mp4", out / "thumbnail.jpg", {"title": x["title"][:100], "description": desc,
                         "tags": [t for t in meta["tags"] if len(t) < 30][:12]}, c2)
            log.info("extra short %s public at %s", sid, c2["youtube"].get("publish_at", "owner's release"))
            comment(sid, f"পুরো গল্প এখানে 👉 https://youtu.be/{vid}")
            ids.append(sid)
            rid = AUTO_PUBLISH and fb_reel(o / "short.mp4", x["title"], vid, ep.get("series"), when)
            if rid:
                FB_EXTRA.append(rid)  # recorded so a re-upload can relink their captions (relink.py)
        except Exception as e:  # noqa: BLE001 - extras are optional
            log.warning("extra short %d failed: %s", i + 1, e)
    return ids


def main():
    sys.path.insert(0, str(LF))
    if "--post-comments" in sys.argv:
        post_pending_comments()
        return
    name = sys.argv[sys.argv.index("--episode") + 1] if "--episode" in sys.argv else next_episode()
    if not name and "--auto-write" in sys.argv:  # free-LLM fallback only on request: scripts are written and
        name = new_episode()                     # reviewed by Claude and queued ahead (tools/longform/queue.txt)
    if not name:
        log.info("no reviewed episode in tools/longform/queue.txt: nothing to publish today")
        return
    ep_file = LF / "episodes" / f"{name}.json"
    ep = json.loads(ep_file.read_text())
    out = ROOT / "output/longform" / name
    out.mkdir(parents=True, exist_ok=True)
    log.info("episode %s: %s", name, ep["title"])
    # 1. images (skips any that exist; retried shots that failed stay missing -> fail loudly below)
    if not ep.get("film"):  # a code-drawn film (film.py) has no paintings
        from images_cf import missing as unpainted
        from preflight import check_set as set_open
        lost = [i for i in unpainted(ep, ROOT / ep["img_dir"], name) if i in {s["id"] for sc in ep["scenes"] for s in sc["shots"]}]
        if lost and not set_open(name, ep):  # reviewed as a set: a build may not paint anything new into it
            sys.exit(f"reviewed pictures did not arrive, nothing painted: {lost}")
        subprocess.run([sys.executable, str(LF / "images_cf.py"), str(ep_file), str(ROOT / ep["img_dir"])], check=True)
    shots = [sh["id"] for sc in ep["scenes"] for sh in sc["shots"] if not sh.get("reuse")]
    missing = [i for i in shots if not (ROOT / ep["img_dir"] / f"{i}.jpg").exists()]
    if missing:
        sys.exit(f"images missing (Cloudflare quota or errors): {missing}; re-run tomorrow")
    if "--no-upload" not in sys.argv and not ep.get("film"):  # stop here, not after a 50-minute render (27 Dec 2026)
        from preflight import check_framing, check_pictures, check_set
        if fails := check_pictures(name, ep, ROOT / ep["img_dir"]) + check_set(name, ep) + check_framing(name, ep):
            sys.exit("upload check would fail, nothing rendered:\n  " + "\n  ".join(fails))
    # 2-4. voice, render, captions, metadata
    subprocess.run([sys.executable, str(LF / "build_episode.py"), str(ep_file), str(out)], check=True)
    if ep.get("film"):  # its thumbnail is drawn and reviewed beforehand
        shutil.copy(LF / "thumbs" / name / "thumb_a.jpg", out / "thumbnail.jpg")
    else:
        make_thumbnails(name, out)
    if "--no-upload" in sys.argv:
        prepaint(name)
        return
    from preflight import check  # voice, reviewed pictures, cards, video: any failure stops the upload
    fails = check(name, ep, out, ROOT / ep["img_dir"])
    if fails:
        sys.exit("upload check failed, nothing uploaded:\n  " + "\n  ".join(fails))
    log.info("upload check passed")
    from bvg.config import load_config
    from bvg.upload import credentials_available, upload
    if not credentials_available():
        sys.exit("YouTube secrets missing (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN)")
    cfg = load_config(None)
    cfg["youtube"].update(ep.get("youtube_settings", {"publish_hour_local": 19, "timezone": "Asia/Kolkata",
                                                      "category_id": "24", "privacy": "public"}))
    if not AUTO_PUBLISH:
        cfg["youtube"].update(publish_hour_local=None, publish_at=None, privacy="private")
    meta = json.loads((out / "meta.json").read_text())
    vid = upload(out / "video.mp4", out / "thumbnail.jpg", meta, cfg, out / "captions.srt")
    chan = json.loads((LF / "channel.json").read_text()) if (LF / "channel.json").exists() else {}
    from playlists import lane
    for pl in (chan.get("playlist_id"), (chan.get("lane_playlists") or {}).get(lane(ep))
               or (chan.get("series_playlists") or {}).get(ep.get("series"))):
        if not pl:
            continue
        try:
            from bvg.upload import _service
            _service().playlistItems().insert(part="snippet", body={"snippet": {
                "playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        except Exception as e:  # noqa: BLE001
            log.warning("could not add to the playlist %s: %s", pl, e)
    if meta.get("comment"):
        comment(vid, meta["comment"])
    shorts_on = json.loads((LF / "channel.json").read_text()).get("shorts", True)  # owner, 23 Dec 2026: off for now
    short_id = upload_short(name, out, vid, meta, cfg) if shorts_on else None
    if short_id:  # point the full video's description at its Short too
        try:
            from bvg.upload import _service
            sn = _service().videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
            line = f"▶ ছোট্ট ঝলক (Short): https://youtube.com/shorts/{short_id}\n"
            if "আরও গল্প:\n" in sn["description"]:
                sn["description"] = sn["description"].replace("আরও গল্প:\n", "আরও গল্প:\n" + line, 1)
                keep = ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")
                _service().videos().update(part="snippet", body={"id": vid, "snippet": {
                    k: sn[k] for k in keep if k in sn}}).execute()
        except Exception as e:  # noqa: BLE001
            log.warning("could not add the Short link to the description: %s", e)
    fb_main = None
    if short_id and AUTO_PUBLISH:  # Facebook Reel of the main Short at 19:30 IST, once the full video's link works
        from zoneinfo import ZoneInfo
        tz = ZoneInfo("Asia/Kolkata")
        fb_main = fb_reel(out / "short.mp4", ep["short"]["title"], vid, ep.get("series"),
                          dt.datetime.combine(dt.datetime.now(tz).date(), dt.time(19, 30), tz))
    extras = upload_extra_shorts(name, out, vid, meta, cfg) if shorts_on else []
    pub = json.loads((LF / "published.json").read_text()) if (LF / "published.json").exists() else {}
    # a fixed re-upload keeps the episode's first date, so it doesn't take the next episode's day (next_episode)
    old = pub.get(name, {})
    deleted = []
    if old.get("video"):
        log.info("replacing the earlier upload %s of %s", old["video"], name)
        deleted = delete_replaced(old, keep={vid, short_id, *extras})
    pub[name] = {"video": vid, "date": old.get("date", ist_today()),
                 **({"replaced": old.get("replaced", []) + [old["video"]]} if old.get("video") else {}), "title": meta["title"],
                 **({"short": short_id} if short_id else {}),
                 **({"extra_shorts": extras} if extras else {}),
                 **({"fb_reel": fb_main} if fb_main else {}),
                 **({"fb_extra_reels": FB_EXTRA[:]} if FB_EXTRA else {}),
                 **({"pending_comments": PENDING[:]} if PENDING else {}),
                 **({"deleted": sorted(set(old.get("deleted", [])) | set(deleted))} if deleted or old.get("deleted") else {}),
                 **({} if AUTO_PUBLISH else {"held": True})}
    (LF / "published.json").write_text(json.dumps(pub, ensure_ascii=False, indent=1))
    log.info("uploaded https://youtu.be/%s (%s)", vid, "scheduled" if AUTO_PUBLISH else "private until the owner releases it")
    if not ep.get("film"):  # a film spends no painting money, so it doesn't start painting the next episode either
        prepaint(name)


if __name__ == "__main__":
    main()
