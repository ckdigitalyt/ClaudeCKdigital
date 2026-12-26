"""Views of known videos right now (public data; 1 quota unit per 50 videos). Two runs hours apart give views per hour TODAY, which
totals hide: what is still being watched, what is taking off, what has died.

    python tools/research/refresh.py IDS.txt OUT.json
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bvg.upload import _service  # noqa: E402


def main(ids_file: str, out: str) -> None:
    yt = _service()
    ids = Path(ids_file).read_text().split()
    res = {}
    for k in range(0, len(ids), 50):
        for v in yt.videos().list(part="statistics", id=",".join(ids[k:k + 50]), maxResults=50).execute().get("items", []):
            res[v["id"]] = int(v["statistics"].get("viewCount", 0))
    Path(out).write_text(json.dumps({"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "views": res}))
    print(len(ids), "asked,", len(res), "read")


if __name__ == "__main__":
    main(*sys.argv[1:])
