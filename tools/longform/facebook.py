"""Post a vertical video to the Facebook Page as a Reel (Graph API, Page token; free).

    from facebook import reel
    reel(Path("short.mp4"), "caption", publish_at=unix_seconds_or_None)

Needs META_PAGE_ID and META_PAGE_TOKEN (a Page token made from a long-lived user token never expires).
Returns the video id, or None when the secrets are missing; raises on API errors.
"""
import os
import time
from pathlib import Path

import requests

G = "https://graph.facebook.com/v21.0/"


def available() -> bool:
    return bool(os.environ.get("META_PAGE_ID") and os.environ.get("META_PAGE_TOKEN"))


def _ok(r: requests.Response) -> dict:
    j = r.json()
    if r.status_code >= 400 or "error" in j:
        raise RuntimeError(f"Facebook API: {j.get('error', j)}")
    return j


def reel(video: Path, caption: str, publish_at: int | None = None) -> str | None:
    if not available():
        return None
    pid, tok = os.environ["META_PAGE_ID"], os.environ["META_PAGE_TOKEN"]
    start = _ok(requests.post(G + f"{pid}/video_reels", data={"upload_phase": "start", "access_token": tok},
                              timeout=60))
    vid = start["video_id"]
    with open(video, "rb") as fh:
        _ok(requests.post(start["upload_url"], data=fh, timeout=600, headers={
            "Authorization": "OAuth " + tok, "offset": "0", "file_size": str(Path(video).stat().st_size)}))
    fin = {"upload_phase": "finish", "video_id": vid, "description": caption, "access_token": tok}
    if publish_at and publish_at > time.time() + 15 * 60:
        fin.update(video_state="SCHEDULED", scheduled_publish_time=str(int(publish_at)))
    else:
        fin["video_state"] = "PUBLISHED"
    _ok(requests.post(G + f"{pid}/video_reels", data=fin, timeout=60))
    return vid


def caption(title: str, vid: str, series: str | None) -> str:
    tags = ("#ভূতেরগল্প #bhutergolpo #bengalihorror" if series == "bhoot"
            else "#সেকালেরগল্প #banglagolpo #oldkolkata")
    return (f"{title}\n\nপুরো গল্পটা দেখুন YouTube-এ 👉 https://youtu.be/{vid}\n\n"
            f"{tags} #banglagolpo #গল্পজানলা #reels")
