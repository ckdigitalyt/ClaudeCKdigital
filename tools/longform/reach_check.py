"""Is a video not shown, or shown and not clicked? Thumbnail impressions and click rate per day for the given videos,
from the Reporting API's daily files (about two days late) and, where YouTube offers it, the Analytics API.
usage: reach_check.py VIDEO_ID [VIDEO_ID ...]"""
import csv
import datetime as dt
import io
import sys

import requests
from report import REACH, YTA, token


def daily(rows, ids) -> dict:
    """{video: {day: [impressions, clicks]}} from the rows of the daily files."""
    out: dict = {}
    for r in rows:
        if r["video_id"] in ids:
            n = int(float(r.get("video_thumbnail_impressions") or 0))
            c = out.setdefault(r["video_id"], {}).setdefault(r["date"], [0, 0.0])
            c[0] += n
            c[1] += n * float(r.get("video_thumbnail_impressions_ctr") or 0)
    return out


def main(ids: list[str]) -> None:
    H = {"Authorization": "Bearer " + token()}
    today = dt.date.today().isoformat()
    for v in ids:
        for m, dim in (("videoThumbnailImpressions,videoThumbnailImpressionsClickRate", "day"),
                       ("views,averageViewPercentage", "day"), ("views", "insightTrafficSourceType")):
            j = requests.get(YTA, headers=H, timeout=30, params={
                "ids": "channel==MINE", "startDate": "2026-12-16", "endDate": today, "metrics": m, "dimensions": dim,
                "filters": f"video=={v}"}).json()
            print("REACH analytics", v, m, j.get("rows", j.get("error", {}).get("message")), flush=True)
    jobs = requests.get(REACH + "jobs", headers=H, timeout=30).json().get("jobs", [])
    job = next(j for j in jobs if j["reportTypeId"] == "channel_reach_basic_a1")
    rows, page, last = [], None, ""
    while True:
        r = requests.get(REACH + f"jobs/{job['id']}/reports", headers=H, timeout=30,
                         params={"pageToken": page} if page else {}).json()
        for rep in r.get("reports", []):
            last = max(last, rep["endTime"])
            rows += csv.DictReader(io.StringIO(requests.get(rep["downloadUrl"], headers=H, timeout=60).text))
        page = r.get("nextPageToken")
        if not page:
            break
    print("REACH daily files cover up to", last)
    d = daily(rows, ids)
    for v in ids:
        print("REACH file", v, {k: (n, f"{100 * c / n:.1f}%" if n else "-") for k, (n, c) in sorted(d.get(v, {}).items())})


if __name__ == "__main__":
    main(sys.argv[1:])
