"""Code-drawn films: an episode whose pictures are drawn by code, not painted (owner's animation style, 24 Dec 2026).

An episode with "film": "tools/longform/film/NAME" has no painted shots. Each scene names its shot in "film.html" with
"film": "<shot id>". Voice, pauses, music, sounds, chapters and captions come from the normal build
(build_episode.py); this module writes the shot timings (cues.js) from the real voice, renders the frames with a
headless browser in parallel processes, and adds the sound mix of tools/short/make_short.py.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RENDER = Path(__file__).resolve().parent / "film" / "render.js"
FPS = 30
STEP = 0.36  # one footfall in the drawings; the runner's bells sound on it


def film_sha(ep: dict) -> str:
    """Fingerprint of the drawings: the upload check compares it with the reviewed one."""
    h = hashlib.sha1(RENDER.read_bytes())
    for f in sorted((ROOT / ep["film"]).glob("*")):
        if f.is_file():
            h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()


def cues(ep: dict, scenes: list, total: float) -> list:
    """Shot timings: each scene's shot runs over its line and the pause after it; "end" is the end card."""
    out = [{"id": s["film"], "k": s.get("k"), "s0": st["t0"], "s1": st["t1"]} for s, st in zip(ep["scenes"], scenes)]
    return out + [{"id": "end", "k": None, "s0": out[-1]["s1"], "s1": round(total, 2)}]


def on_step(sfx: list) -> list:
    """The runner's bells start on a footfall."""
    return [{**f, "t": round(round(f["t"] / STEP) * STEP, 3)} if f["kind"] == "jhun" else f for f in sfx]


def add_bells(audio: Path, sfx: list, seed: int) -> None:
    """The runner's bells, the film's own sound, are laid over the finished mix: in the music bed they would be
    ducked under the voice until nobody hears them. "gain" is their peak level (0..1 of full scale)."""
    import numpy as np
    import soundfile as sf
    from bvg.score import SFX
    x, sr = sf.read(audio, dtype="float32")
    rng = np.random.default_rng(seed)
    for f in sfx:
        y = SFX[f["kind"]](rng, float(f.get("dur", 4.0)))
        k = min(len(y) // 4, int(0.5 * sr))
        y[:k] *= np.linspace(0.3, 1, k)
        y[-k:] *= np.linspace(1, 0, k)
        p = int(f["t"] * sr)
        y = y[: max(0, len(x) - p)] / (np.abs(y).max() + 1e-9) * float(f.get("gain", 0.25))
        x[p:p + len(y)] += y[:, None]
    sf.write(audio, x / max(1.0, float(np.abs(x).max()) / 0.89), sr, subtype="PCM_16")


def mix(spec: dict, total: float, audio: Path) -> None:
    sys.path[:0] = [str(ROOT), str(ROOT / "tools/short")]
    import make_short
    sfx = on_step(spec["sfx"])
    bells = [f for f in sfx if f["kind"].startswith("jhun")]
    make_short.sound({**spec, "sfx": [f for f in sfx if f not in bells]}, total, Path(spec["audio"]), audio)
    add_bells(audio, bells, int(spec.get("seed", 3)))


def prepare(ep: dict, scenes: list, total: float, out: Path) -> Path:
    work = out / "film"
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(ROOT / ep["film"], work)
    shutil.copy(ROOT / "assets/fonts/NotoSerifBengali.ttf", work)
    (work / "cues.js").write_text("window.CUES=" + json.dumps(cues(ep, scenes, total), ensure_ascii=False))
    return work / "film.html"


def render(ep: dict, spec: dict, scenes: list, out: Path) -> None:
    total = spec["phrases"][-1]["t1"] + spec["tail"]
    page = prepare(ep, scenes, total, out)
    audio = out / "film.audio.wav"
    mix(spec, total, audio)
    n, k = int(total * FPS), max(1, os.cpu_count() or 1)
    marks = [n * i // k for i in range(k + 1)]
    parts = [out / f"part{i}.mp4" for i in range(k)]
    runs = [subprocess.Popen(["node", str(RENDER), str(page), str(p), str(a), str(b)])
            for p, a, b in zip(parts, marks, marks[1:])]
    if any([r.wait() for r in runs]):
        raise SystemExit("film: a render process failed")
    (out / "parts.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(out / "parts.txt"),
                    "-i", str(audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(out / "video.mp4")], check=True)
    for p in [*parts, audio, out / "parts.txt"]:
        p.unlink()
    print(f"film rendered: {n} frames in {k} processes", flush=True)
