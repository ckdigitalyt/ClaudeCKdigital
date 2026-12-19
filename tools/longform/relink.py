"""After a fixed episode is re-uploaded under a new video id: point every link at the new id.

    python tools/longform/relink.py OLD_ID NEW_ID [--fb REEL_ID,REEL_ID,...]

- tools/longform/published.json: the episode's video id and its queued comments.
- YouTube: the descriptions of the episode's Shorts (needs YT_* secrets).
- Facebook: the captions of the given Reels, and of the Reels recorded in published.json (needs META_PAGE_*).
"""
import json
import os
import sys
from pathlib import Path

import requests

LF = Path(__file__).parent
G = "https://graph.facebook.com/v21.0/"


def main(old: str, new: str, reels: list[str]) -> None:
    pub = json.loads((LF / "published.json").read_text())
    name = next((k for k, v in pub.items() if v.get("video") == old), None)
    if name:
        v = pub[name]
        v["video"] = new
        v["pending_comments"] = [[new if vid == old else vid, text.replace(old, new)]
                                 for vid, text in v.get("pending_comments", [])]
        reels += [r for r in [v.get("fb_reel"), *v.get("fb_extra_reels", [])] if r and r not in reels]
        (LF / "published.json").write_text(json.dumps(pub, ensure_ascii=False, indent=1))
        print("published.json:", name, old, "->", new)
        if os.environ.get("YT_REFRESH_TOKEN"):
            sys.path.insert(0, str(LF.parents[1]))
            from bvg.upload import _service
            yt = _service()
            for sid in [v.get("short"), *v.get("extra_shorts", [])]:
                if not sid:
                    continue
                sn = yt.videos().list(part="snippet", id=sid).execute()["items"][0]["snippet"]
                if old in sn["description"]:
                    keep = ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")
                    body = {k: sn[k] for k in keep if k in sn}
                    body["description"] = sn["description"].replace(old, new)
                    yt.videos().update(part="snippet", body={"id": sid, "snippet": body}).execute()
                    print("short", sid, "relinked")
    tok = os.environ.get("META_PAGE_TOKEN")
    for rid in reels if tok else []:
        r = requests.get(G + rid, params={"fields": "description", "access_token": tok}, timeout=60).json()
        desc = r.get("description")
        if not desc or old not in desc:
            print("reel", rid, "unchanged:", r.get("error", {}).get("message", "no old link"))
            continue
        r = requests.post(G + rid, data={"description": desc.replace(old, new), "access_token": tok}, timeout=60)
        print("reel", rid, r.status_code, r.text[:200])


if __name__ == "__main__":
    a = sys.argv[1:]
    fb = a[a.index("--fb") + 1].split(",") if "--fb" in a else []
    main(a[0], a[1], [x for x in fb if x])
