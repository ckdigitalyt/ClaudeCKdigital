"""What titles and thumbnails win for one kind of video (owner, 24 Dec 2026: research packaging before choosing it).

    python tools/longform/packaging_research.py LANE OUT_DIR

Searches YouTube (India and Bangladesh, Bengali) for the lane's phrases, all-time and the last 60 days, most viewed
first; writes OUT_DIR/report.md (views, views/day, length, channel, title) and OUT_DIR/thumbs.jpg, a numbered contact
sheet of the top thumbnails, so the packaging can be judged by eye. Workflow artifact only (the repo is public).
"""
from __future__ import annotations

import datetime as dt
import io
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report import API, iso_secs, token  # noqa: E402

LANES = {
    "cartoon": ["ভূতের কার্টুন", "bhuter cartoon", "bhoot cartoon bangla", "bangla cartoon bhoot",
                "মজার ভূতের গল্প কার্টুন", "ghost cartoon bangla", "ঠাকুমার ঝুলি ভূতের গল্প",
                "bangla funny ghost cartoon"],
    "bhoot": ["ভূতের গল্প", "bhuter golpo", "bengali horror story", "গ্রামবাংলার ভূতের গল্প", "নিশির ডাক"],
    "food": ["বাঙালির খাবারের ইতিহাস", "bengali food history", "সেকালের রান্না", "মিষ্টির ইতিহাস"],
    # one video's own subject in three languages, judged by how far it beat its channel's average (ice, 24 Dec 2026)
    "ice": [("বরফের ইতিহাস", "bn"), ("ফ্রিজের আগে বরফ কলকাতা", "bn"), ("কলকাতার অজানা ইতিহাস", "bn"),
            ("বাঙালির খাবারের অজানা ইতিহাস", "bn"), ("পুরনো কলকাতার গল্প", "bn"), ("बर्फ का इतिहास भारत", "hi"),
            ("फ्रिज से पहले बर्फ कैसे बनती थी", "hi"), ("पुराने जमाने में लोग कैसे रहते थे इतिहास", "hi"),
            ("how ice was shipped from America to India", "en"), ("history of ice trade", "en"),
            ("how people kept food cold before refrigerators", "en"), ("history of indian food documentary", "en")],
    # old kitchens and lost dishes (zamindar kitchen documentary, 24 Dec 2026)
    "kitchen": [("সেকালের রান্নাঘর হেঁশেল", "bn"), ("জমিদার বাড়ির রান্না ইতিহাস", "bn"), ("হারিয়ে যাওয়া বাঙালি রান্না", "bn"),
                ("ঠাকুমার হাতের রান্না সেকাল", "bn"), ("বিধবাদের নিরামিষ রান্না ইতিহাস", "bn"),
                ("100 साल पहले रसोई खाना कैसे बनता था", "hi"), ("दादी नानी के जमाने का खाना इतिहास", "hi"),
                ("राजा महाराजा की रसोई का इतिहास", "hi")],
    # mail runners (dak harkara film, 24 Dec 2026)
    "runner": [("ডাক হরকরা রানার ইতিহাস", "bn"), ("রানার চিঠি জঙ্গল বাঘ ডাক হরকরা", "bn"), ("ডাকহরকরা গল্প কার্টুন", "bn"),
               ("डाक हरकारा इतिहास", "hi"), ("पुराने जमाने में चिट्ठी कैसे पहुंचती थी डाकिया", "hi"),
               ("dak runner history india mail runner", "en"), ("history of indian postal service mail runners", "en")],
    # Bengal's first train (prothom_rail, 25 Dec 2026)
    "rail": [("ভারতের প্রথম রেলগাড়ি ইতিহাস", "bn"), ("হাওড়া স্টেশনের ইতিহাস প্রথম ট্রেন", "bn"), ("বাংলার প্রথম রেল ১৮৫৪", "bn"),
             ("भारत की पहली ट्रेन इतिहास 1853", "hi"), ("अंग्रेजों ने भारत में रेल कैसे बनाई", "hi"),
             ("first train in india history documentary", "en")],
    "history": ["বাংলার ইতিহাস", "সেকালের কলকাতা", "জমিদার বাড়ির ইতিহাস"],
}


def get(H, path, **params):
    r = requests.get(API + path, headers=H, timeout=30, params=params)
    r.raise_for_status()
    return r.json()


# one video each from channels that make "how they lived without X" documentaries: Hindi, then Bengali
PEERS = ["t7PObl9PSg8", "6wlZ2moZUoE", "uVxNPSrhjFM", "NQ4gcoUUkRo", "q8e3We3Xzrk", "rOrQkj2zrk4", "iTFAAYGJbmA"]


# documentary channels rising in December 2026 (seed videos), for picking the next topics (owner, 25 Dec 2026)
TRENDING = PEERS + ["6Wi_Gd-EPNQ", "fQezoFdDElE", "Xpmf8A5bMnk", "2LUJIhG8Tbk", "tNzqlfDLPcI", "yZnIwAKNC6M",
                    "miD541ot4f8", "6pp74etYk8o", "D8F3Cf-ROoA", "aZ6FZ5Oa7tY", "5if9lmLJkCY"]


def peers(out: Path, seeds: list = PEERS) -> None:
    """Best against worst uploads inside the same channel (older than 5 days, over 3 minutes): packaging and topic,
    with the size of the channel taken out."""
    from PIL import Image, ImageDraw
    H, now = {"Authorization": f"Bearer {token()}"}, dt.datetime.now(dt.timezone.utc)
    seeds = get(H, "videos", part="snippet", id=",".join(seeds))["items"]
    chans = get(H, "channels", part="snippet,statistics,contentDetails",
                id=",".join({v["snippet"]["channelId"] for v in seeds}))["items"]
    lines, tiles, hot = ["# Best and worst inside the same channel", ""], [], []
    for c in chans:
        ids, page = [], {}
        for _ in range(4):
            r = get(H, "playlistItems", part="contentDetails", maxResults=50,
                    playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], **page)
            ids += [i["contentDetails"]["videoId"] for i in r["items"]]
            if "nextPageToken" not in r:
                break
            page = {"pageToken": r["nextPageToken"]}
        vs = []
        for k in range(0, len(ids), 50):
            vs += get(H, "videos", part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50]))["items"]
        rows = []
        for v in vs:
            age = (now - dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).days
            if age >= 5 and iso_secs(v["contentDetails"]["duration"]) > 180:
                rows.append((int(v["statistics"].get("viewCount", 0)), age, v))
        rows.sort(key=lambda r: -r[0])
        if not rows:
            continue
        lines += [f"## {c['snippet']['title']}: {int(c['statistics'].get('subscriberCount', 0)):,} subscribers, "
                  f"{len(rows)} long videos, median {rows[len(rows) // 2][0]:,}", ""]
        med = max(1, rows[len(rows) // 2][0])
        hot += [(n / max(1, age), n, age, n / med, c["snippet"]["title"], v["snippet"]["title"], v["id"])
                for n, age, v in rows if age <= 60]
        k = min(8, len(rows) // 2)
        for head, part in (("BEST", rows[:k]), ("WORST", rows[-k:] if k else [])):
            lines.append(head)
            for n, age, v in part:
                lines.append(f"- {n:,} ({age}d) {v['snippet']['title']} https://youtu.be/{v['id']}")
            tiles.append([(n, v["snippet"]["thumbnails"].get("medium", {}).get("url")) for n, _, v in part[:6]])
        lines.append("")
    lines += ["## Last 60 days, all these channels, most views per day", ""]
    for day, n, age, x, ch, t, vid in sorted(hot, reverse=True)[:80]:
        lines.append(f"- {day:,.0f}/day, {n:,} ({age}d), {x:.1f}x channel median | {ch} | {t} https://youtu.be/{vid}")
    sheet = Image.new("RGB", (320 * 6, 180 * len(tiles)), "black")
    for y, row in enumerate(tiles):
        for x, (n, url) in enumerate(row):
            im = Image.open(io.BytesIO(requests.get(url, timeout=20).content)).convert("RGB").resize((320, 180))
            d = ImageDraw.Draw(im)
            d.rectangle((0, 166, 120, 180), fill="black")
            d.text((3, 167), f"{'WORST' if y % 2 else 'BEST'} {n:,}", fill="yellow")
            sheet.paste(im, (x * 320, y * 180))
    sheet.save(out / "thumbs.jpg", quality=88)
    (out / "report.md").write_text("\n".join(lines))


# kitchen, household and "how they lived" videos: hits first, then weak ones on the same subjects
BUILD = ("rOrQkj2zrk4 vv0rQAnFJJ8 wo4Stnz8LnY 5g7esKVsdmo A-Hyp1iWf2U q8e3We3Xzrk NQ4gcoUUkRo iTFAAYGJbmA 1xKdXdFq4Ng "
         "s1hODcjthMk t7PObl9PSg8 cPCBRW8SLzQ nmU0p2CGpTI ks5aI3yy0yQ ghiYwBvaySo 5kKezXaSp8I ns-NPPJhumc").split()


def built(out: Path) -> None:
    """How hits are built: length, likes and comments per 1,000 views, description with chapters, best-liked comments."""
    H, now = {"Authorization": f"Bearer {token()}"}, dt.datetime.now(dt.timezone.utc)
    lines = []
    for v in get(H, "videos", part="snippet,statistics,contentDetails", id=",".join(BUILD))["items"]:
        st, sn = v["statistics"], v["snippet"]
        n, s = int(st.get("viewCount", 0)), iso_secs(v["contentDetails"]["duration"])
        age = (now - dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).days
        per = [1000 * int(st.get(k, 0)) / max(1, n) for k in ("likeCount", "commentCount")]
        lines += [f"## {sn['title']}", f"{v['id']} | {n:,} views, {age}d | {s // 60}:{s % 60:02d} | "
                  f"likes/1k {per[0]:.1f} | comments/1k {per[1]:.2f} | {sn['channelTitle']}", "", sn["description"][:1500], ""]
        try:
            top = get(H, "commentThreads", part="snippet", videoId=v["id"], order="relevance", maxResults=50,
                      textFormat="plainText")["items"]
        except Exception as e:  # noqa: BLE001
            top, _ = [], lines.append(f"(comments: {e})")
        top = sorted((t["snippet"]["topLevelComment"]["snippet"] for t in top), key=lambda c: -c["likeCount"])[:14]
        lines += [f"- [{c['likeCount']}] {' '.join(c['textDisplay'].split())[:330]}" for c in top] + [""]
    (out / "report.md").write_text("\n".join(lines))


def main(lane: str, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    if lane == "built":
        return built(out)
    if lane == "peers":
        return peers(out)
    if lane == "trending":
        return peers(out, TRENDING)
    H = {"Authorization": f"Bearer {token()}"}
    now = dt.datetime.now(dt.timezone.utc)
    since = (now - dt.timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids: dict[str, set] = {}
    for q in LANES[lane]:
        q, lang = q if isinstance(q, tuple) else (q, "bn")
        ice = lane in ("ice", "kitchen", "runner", "rail")  # relevance keeps it on the subject; one region, to spare the API's daily allowance
        for region in ("IN",) if ice else ("IN", "BD"):
            for extra, tag in ((({"order": "relevance"}, "all"), ({}, "all")) if ice else
                               (({}, "all"), ({"publishedAfter": since}, "60d"))):
                try:
                    res = get(H, "search", **{"part": "snippet", "q": q, "type": "video", "order": "viewCount",
                                              "maxResults": 50, "regionCode": region, "relevanceLanguage": lang, **extra})
                except Exception as e:  # noqa: BLE001
                    print("search failed", q, region, e)
                    continue
                for it in res.get("items", []):
                    ids.setdefault(it["id"]["videoId"], set()).add(tag)
    vs, keys = [], list(ids)
    for k in range(0, len(keys), 50):
        vs += get(H, "videos", part="snippet,statistics,contentDetails", id=",".join(keys[k:k + 50]))["items"]
    chans, avg = list({v["snippet"]["channelId"] for v in vs}), {}
    for k in range(0, len(chans), 50):
        for c in get(H, "channels", part="statistics", id=",".join(chans[k:k + 50])).get("items", []):
            st = c["statistics"]
            avg[c["id"]] = int(st.get("viewCount", 0)) / max(1, int(st.get("videoCount", 1)))
    rows = []
    for v in vs:
        s = iso_secs(v["contentDetails"]["duration"])
        if s < 120:
            continue
        pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        n = int(v["statistics"].get("viewCount", 0))
        rows.append(dict(id=v["id"], n=n, day=n / max(1.0, (now - pub).days), pub=pub, s=s,
                         x=n / max(1.0, avg.get(v["snippet"]["channelId"], 0) or n or 1.0),
                         ch=v["snippet"]["channelTitle"], t=v["snippet"]["title"].replace("|", "/"),
                         likes=int(v["statistics"].get("likeCount", 0)),
                         th=(v["snippet"]["thumbnails"].get("high") or v["snippet"]["thumbnails"]["default"])["url"]))
    alltime = sorted(rows, key=lambda r: -r["n"])[:40]
    recent = sorted([r for r in rows if (now - r["pub"]).days <= 60], key=lambda r: -r["day"])[:40]
    if lane in ("ice", "kitchen", "runner", "rail"):  # what beat its own channel: packaging and topic, not the size of the channel
        recent = sorted([r for r in rows if r["n"] >= 30000], key=lambda r: -r["x"])[:40]
    lines = [f"# Packaging research: {lane} — {now:%Y-%m-%d}", ""]
    num = {}
    for head, lst in (("All time, most viewed", alltime), ("Most above its channel's average" if lane in ("ice", "kitchen", "runner", "rail") else "Last 60 days, most views per day", recent)):
        lines += [f"## {head}", "", "| # | views | x channel average | views/day | published | length | channel | title |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in lst:
            num.setdefault(r["id"], len(num) + 1)
            lines.append(f"| {num[r['id']]} | {r['n']:,} | {r['x']:.1f} | {r['day']:,.0f} | {r['pub']:%Y-%m-%d} | "
                         f"{r['s'] // 60}:{r['s'] % 60:02d} | {r['ch'][:28]} | [{r['t'][:120]}](https://youtu.be/{r['id']}) |")
        lines.append("")
    (out / "report.md").write_text("\n".join(lines))
    from PIL import Image, ImageDraw
    order = sorted(num, key=num.get)[:72]
    by = {r["id"]: r for r in rows}
    W, Hh = 480, 270
    sheet = Image.new("RGB", (W * 6, Hh * ((len(order) + 5) // 6)), "black")
    for i, vid in enumerate(order):
        try:
            im = Image.open(io.BytesIO(requests.get(by[vid]["th"], timeout=20).content)).convert("RGB")
        except Exception:  # noqa: BLE001
            continue
        w, h = im.size
        c = int((h - w * 9 / 16) / 2)
        im = im.crop((0, max(0, c), w, h - max(0, c))).resize((W, Hh))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 150, 30), fill="black")
        d.text((6, 8), f"#{num[vid]} {by[vid]['n'] // 1000}k", fill="yellow")
        sheet.paste(im, (W * (i % 6), Hh * (i // 6)))
    sheet.save(out / "thumbs.jpg", quality=88)
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
