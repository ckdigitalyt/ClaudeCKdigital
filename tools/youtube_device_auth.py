"""Authorise the YouTube channel from a phone (OAuth device flow); prints the refresh token.

Needs an OAuth client of type "TVs and Limited Input devices" (Google Cloud Console -> APIs & Services ->
Credentials), YouTube Data API v3 enabled, and the OAuth consent screen published ("In production"),
otherwise the refresh token stops working after 7 days.

    YT_CLIENT_ID=... YT_CLIENT_SECRET=... python tools/youtube_device_auth.py [token_file]

Open the printed address on any phone or computer, type the code, sign in with the Google account that
owns the channel and pick the channel. The refresh token goes to token_file (default: printed only).
"""
import json
import os
import sys
import time

import requests

SCOPE = ("https://www.googleapis.com/auth/youtube "  # upload, thumbnails, playlists
         "https://www.googleapis.com/auth/youtube.force-ssl")  # captions need this one
cid, secret = os.environ["YT_CLIENT_ID"], os.environ["YT_CLIENT_SECRET"]
r = requests.post("https://oauth2.googleapis.com/device/code", data={"client_id": cid, "scope": SCOPE}, timeout=30)
r.raise_for_status()
d = r.json()
print(f"\nOpen {d['verification_url']} and enter the code:  {d['user_code']}\n", flush=True)
interval, deadline = d.get("interval", 5), time.time() + d["expires_in"]
while time.time() < deadline:
    time.sleep(interval)
    t = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": cid, "client_secret": secret, "device_code": d["device_code"],
        "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}).json()
    if "refresh_token" in t:
        if len(sys.argv) > 1:
            open(sys.argv[1], "w").write(json.dumps({"refresh_token": t["refresh_token"]}))
            print("authorised; refresh token saved to", sys.argv[1])
        else:
            print("YT_REFRESH_TOKEN =", t["refresh_token"])
        break
    err = t.get("error")
    if err == "slow_down":
        interval += 5
    elif err != "authorization_pending":
        sys.exit(f"failed: {t}")
else:
    sys.exit("code expired; run again")
