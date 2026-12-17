"""One-time helper: obtain a YouTube OAuth refresh token for the GitHub secrets.

1. Google Cloud Console -> new project -> enable "YouTube Data API v3".
2. OAuth consent screen: External, add your Google account as a Test user
   (or publish the app so the refresh token does not expire after 7 days).
3. Credentials -> Create OAuth client ID -> "Desktop app" -> download JSON as client_secret.json.
4. Run on your own computer:   pip install google-auth-oauthlib && python tools/get_youtube_token.py
   Sign in with the Google account that owns the Bengali channel (choose the channel if asked).
5. Copy the printed values into GitHub -> Settings -> Secrets and variables -> Actions:
   YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
"""
import json
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]

path = sys.argv[1] if len(sys.argv) > 1 else "client_secret.json"
flow = InstalledAppFlow.from_client_secrets_file(path, SCOPES)
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
info = json.load(open(path))
client = info.get("installed") or info.get("web")
print("\nAdd these as GitHub Actions secrets:\n")
print("YT_CLIENT_ID     =", client["client_id"])
print("YT_CLIENT_SECRET =", client["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
