"""YouTube upload via the official Data API v3 (free quota: 10,000 units/day;
one upload = 1,600 units, thumbnail = 50, caption = 400).

Needs GitHub secrets / env vars: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
(obtain once with tools/youtube_device_auth.py from a phone, or tools/get_youtube_token.py).
"""
from __future__ import annotations

import datetime as dt
import logging
import os
import time
from pathlib import Path
from zoneinfo import ZoneInfo

log = logging.getLogger("bvg.upload")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]


def credentials_available() -> bool:
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def _service():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def _publish_at(cfg) -> str | None:
    if cfg["youtube"].get("publish_at"):  # an exact time (RFC 3339, UTC), e.g. for extra Shorts on later days
        return cfg["youtube"]["publish_at"]
    hour = cfg["youtube"].get("publish_hour_local")
    if hour is None:
        return None
    tz = ZoneInfo(cfg["youtube"].get("timezone", "Asia/Dhaka"))
    now = dt.datetime.now(tz)
    when = now.replace(hour=int(hour), minute=0, second=0, microsecond=0)
    if when <= now + dt.timedelta(minutes=20):
        when += dt.timedelta(days=1)
    return when.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def upload(video: Path, thumbnail: Path, meta: dict, cfg, srt: Path | None = None) -> str:
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    yt = _service()
    y = cfg["youtube"]
    publish_at = _publish_at(cfg)
    status = {
        "privacyStatus": "private" if publish_at else y["privacy"],
        "selfDeclaredMadeForKids": bool(y["made_for_kids"]),
        "containsSyntheticMedia": bool(y.get("contains_synthetic_media", True)),
    }
    if publish_at:
        status["publishAt"] = publish_at
    body = {
        "snippet": {
            "title": meta["title"],
            "description": meta["description"],
            "tags": meta["tags"],
            "categoryId": str(y["category_id"]),
            "defaultLanguage": "bn",
            "defaultAudioLanguage": "bn",
        },
        "status": status,
    }
    media = MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp, retries = None, 0
    while resp is None:
        try:
            st, resp = req.next_chunk()
            if st:
                log.info("upload %d%%", int(st.progress() * 100))
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and retries < 6:
                retries += 1
                time.sleep(2 ** retries)
                continue
            raise
    vid = resp["id"]
    log.info("uploaded https://youtu.be/%s (privacy=%s, publishAt=%s)", vid, status["privacyStatus"], publish_at)
    if status["containsSyntheticMedia"] and not resp.get("status", {}).get("containsSyntheticMedia"):
        try:  # videos.insert can drop the AI-disclosure flag; set it again (keeping the schedule)
            yt.videos().update(part="status", body={"id": vid, "status": status}).execute()
        except HttpError as e:
            log.warning("could not set the altered/synthetic content flag: %s", e)
    try:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumbnail), mimetype="image/jpeg")).execute()
    except HttpError as e:  # needs a phone-verified channel
        log.warning("thumbnail upload failed (is the channel phone-verified?): %s", e)
    if srt and y.get("upload_captions"):
        try:
            yt.captions().insert(
                part="snippet",
                body={"snippet": {"videoId": vid, "language": "bn", "name": "বাংলা", "isDraft": False}},
                media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream"),
            ).execute()
        except HttpError as e:
            log.warning("caption upload failed: %s", e)
    return vid
