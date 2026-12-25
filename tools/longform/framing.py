"""What the camera really shows: the first and last frame of every shot, on contact sheets, before the long build.
    python tools/longform/framing.py NAME [OUTDIR]
Needs the pictures in the episode's img_dir. Look for cut-off heads and food lost below the edge; fix a shot with
"cy" (0 = top edge of the picture, 1 = bottom) and "crop_fy" (which slice of the picture is kept, same scale)."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/short"), str(ROOT / "tools/longform")]
import build_episode as be  # noqa: E402
import make_short as ms  # noqa: E402

CPS = 13.0  # Bengali characters read per second: close enough to know which shots the fast opening re-cuts


READ_CPS = 11.5  # what the finished kitchen and picnic videos really ran at (25 Dec 2026)


def long_holds(ep: dict, limit: float = 8.0) -> list:
    """Pictures that stay up longer than `limit` seconds, zooms on the same picture counted as one (owner, 25 Dec)."""
    runs = []
    for s in ep["scenes"]:
        span = len(s["narration_bn"]) / READ_CPS + min(s.get("gap", 0.8), 1.0)
        tot = sum(x.get("w", 1.0) for x in s["shots"])
        for x in s["shots"]:
            pic, d = x.get("reuse") or x["id"], span * x.get("w", 1.0) / tot
            if runs and runs[-1][0] == pic:
                runs[-1][1] += d
            else:
                runs.append([pic, d])
    return [(p, round(d, 1)) for p, d in runs if d > limit]


def shots_of(ep: dict) -> list:
    out, t = [], 0.0
    for s in ep["scenes"]:
        span = len(s["narration_bn"]) / CPS + s.get("gap", 0.8)
        tot = sum(x.get("w", 1.0) for x in s["shots"])
        for x in s["shots"]:
            d = {k: v for k, v in x.items() if k not in ("p", "chars", "reuse", "light", "archive")}
            d["img"] = f'{ep["img_dir"]}/{x.get("reuse", x["id"])}.jpg'
            if x.get("archive"):  # the real old picture is what the viewer sees (its head was cut off in saban_shampoo, 25 Dec)
                d["img"] = x["archive"]
            if isinstance(d.get("zoom"), (int, float)):
                d["zoom"] = [float(d["zoom"]), float(d["zoom"]) + 0.08]
            d["t0"] = t
            t += span * x.get("w", 1.0) / tot
            out.append(d)
    return out if ep.get("slow_open") else be.quicken(out, t)


def tile(d: dict) -> Image.Image:
    ms.W, ms.H = 1920, 1080
    base = ms.load_shot(d)
    im = Image.new("RGB", (640, 180))
    for k, p in enumerate((0.0, 1.0)):
        im.paste(ms.render_shot(d, base, p).resize((320, 180)), (320 * k, 0))
    ImageDraw.Draw(im).text((4, 4), f'{d["id"]} {d["t0"]:.0f}s', fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    return im


if __name__ == "__main__":
    name = sys.argv[1]
    out = Path(sys.argv[2] if len(sys.argv) > 2 else f"out/{name}/framing")
    out.mkdir(parents=True, exist_ok=True)
    shots = shots_of(json.loads((ROOT / f"tools/longform/episodes/{name}.json").read_text()))
    with Pool() as pool:
        tiles = pool.map(tile, shots)
    for n in range(0, len(tiles), 15):
        sheet = Image.new("RGB", (3 * 646, 5 * 186))
        for k, im in enumerate(tiles[n:n + 15]):
            sheet.paste(im, (k % 3 * 646, k // 3 * 186))
        sheet.save(out / f"framing_{n // 15 + 1}.jpg", quality=88)
    print(len(tiles), "shots ->", out)
    ep = json.loads((ROOT / f"tools/longform/episodes/{name}.json").read_text())
    print("held too long, needs another picture:", long_holds(ep) or "none")
