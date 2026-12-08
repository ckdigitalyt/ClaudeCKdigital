"""Copyright-free background score.

If royalty-free tracks exist in assets/music they are used (looped). Otherwise a
calm Indian-classical style bed is synthesised: a plucked tanpura drone
(Pa-Sa'-Sa'-Sa cycle) over a soft harmonium-like pad, so there is never a
Content-ID risk.
"""
from __future__ import annotations

import logging
import random
import subprocess
import wave
from pathlib import Path

import numpy as np

from .config import ROOT

log = logging.getLogger("bvg.music")
SR = 48000


def _pluck(freq: float, dur: float, rng) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    sig = np.zeros_like(t)
    for h in range(1, 14):
        # jawari: bright, slowly evolving upper harmonics
        amp = (1.0 / h ** 0.9) * (1 + 0.35 * np.sin(2 * np.pi * (0.4 + 0.15 * h) * t + rng.uniform(0, 6)))
        decay = np.exp(-t * (0.9 + 0.12 * h))
        sig += amp * decay * np.sin(2 * np.pi * freq * h * (1 + rng.uniform(-0.0004, 0.0004)) * t)
    attack = np.minimum(1.0, t / 0.01)
    return sig * attack


def synth_score(duration: float, out: Path, seed: int = 0) -> Path:
    rng = np.random.default_rng(seed)
    sa = float(rng.choice([123.47, 130.81, 138.59, 146.83]))  # B2 / C3 / C#3 / D3
    pa = sa * 1.5
    n = int((duration + 2) * SR)
    left, right = np.zeros(n, np.float32), np.zeros(n, np.float32)

    # tanpura plucks
    notes = [pa / 2 * 1.0, sa, sa, sa / 2]
    cache = {f: _pluck(f, 4.5, rng).astype(np.float32) for f in set(notes)}
    pos, k, step = 0, 0, 1.15
    while pos < n:
        f = notes[k % 4]
        p = cache[f]
        end = min(n, pos + len(p))
        pan = 0.35 + 0.3 * (k % 4) / 3
        gain = 0.18 * rng.uniform(0.85, 1.0)
        left[pos:end] += p[: end - pos] * gain * (1 - pan)
        right[pos:end] += p[: end - pos] * gain * pan
        k += 1
        pos += int(step * SR * rng.uniform(0.97, 1.03)) + (int(0.6 * SR) if k % 4 == 0 else 0)

    # soft pad (Sa + Pa + Sa') with slow swells
    t = np.arange(n, dtype=np.float32) / SR
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / 23.0 - np.pi / 2)
    pad = np.zeros(n, np.float32)
    for f, a in ((sa / 2, 0.5), (sa, 0.35), (pa, 0.22), (sa * 2, 0.12)):
        for det in (-0.6, 0.6):
            pad += a * np.sin(2 * np.pi * (f + det) * t, dtype=np.float32)
    pad *= (0.05 + 0.05 * swell)
    left += pad
    right += pad

    fade = int(3 * SR)
    env = np.ones(n, np.float32)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    stereo = np.stack([left * env, right * env], axis=1)
    stereo /= max(1e-6, np.abs(stereo).max()) / 0.8
    raw = out.with_suffix(".raw.wav")
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    # room reverb + gentle low-pass so it sits behind the voice
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
         "-af", "aecho=0.8:0.6:70|140|260:0.35|0.25|0.15,lowpass=f=5000,highpass=f=60",
         "-t", f"{duration:.2f}", str(out)],
        check=True,
    )
    raw.unlink(missing_ok=True)
    return out


def make_music(duration: float, workdir: Path, cfg, seed: int = 0) -> Path | None:
    mcfg = cfg["music"]
    if not mcfg.get("enabled", True):
        return None
    out = workdir / "music.wav"
    lib = ROOT / mcfg.get("library_dir", "assets/music")
    tracks = sorted([p for p in lib.glob("*") if p.suffix.lower() in {".mp3", ".wav", ".ogg", ".m4a"}])
    if tracks:
        track = random.Random(seed).choice(tracks)
        log.info("music: library track %s", track.name)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(track),
             "-t", f"{duration:.2f}", "-ac", "2", "-ar", str(SR),
             "-af", f"afade=t=in:d=2,afade=t=out:st={max(0, duration - 4):.2f}:d=4", str(out)],
            check=True,
        )
        return out
    log.info("music: synthesising tanpura score (%.0fs)", duration)
    return synth_score(duration, out, seed)
