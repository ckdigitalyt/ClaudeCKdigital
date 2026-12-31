"""Cue-based story score + sound effects, synthesised from scratch (no samples, so no Content ID risk).

    render_score(cues, sfx, duration, out_wav, seed)

cues: [{"t0", "t1", "mood"}], mood one of
    mystery   low drone, sparse bell plucks, slow pulse        (cold open, suspense)
    dawn      tanpura + soft bansuri-like flute phrases         (morning, calm)
    festive   tanpura + dhol/khol keherwa groove + shehnai       (ceremony, celebration)
    hush      near silence: a thin drone that thins out          (just before a reveal)
    reveal    swelling pad + temple bell                         (the big moment)
    farewell  slow shehnai in raga Bhairavi over a pad           (sadness, goodbye)
    outro     tanpura + pad, gentle                              (call to action / end card)
Cues crossfade over 1.5 s. sfx: [{"t", "kind": conch|ulu|bell|crowd|fire|drum_roll|owl|jackal|footsteps|heartbeat|knock|thunder|dog_howl
     or an ambience bed crickets|wind|rain|water|frogs, "gain", "dur"}].
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np
from functools import lru_cache

SR = 48000
MUSIC_RMS = 0.085  # recorded cues: loudness before the episode's score_gain (procedural cues peak at 0.5)
XF = 1.5

BHAIRAVI = [0, 1, 3, 5, 7, 8, 10, 12, 13, 15]
MAJOR = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]
BHUPALI = [0, 2, 4, 7, 9, 12, 14, 16]


def _t(n):
    return np.arange(n, dtype=np.float32) / SR


def _env(n, a=0.04, r=0.12):
    e = np.ones(n, np.float32)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def _lowpass(x, cutoff):
    k = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (k / cutoff) ** 4), len(x)).astype(np.float32)


def _band(x, lo, hi):
    k = np.fft.rfftfreq(len(x), 1 / SR)
    s = np.fft.rfft(x)
    s[(k < lo) | (k > hi)] *= 0.02
    return np.fft.irfft(s, len(x)).astype(np.float32)


# ------------------------------------------------------------------ instruments
def pluck(f, dur, rng, bright=13):
    n = int(dur * SR)
    t = _t(n)
    sig = np.zeros(n, np.float32)
    for h in range(1, bright + 1):
        amp = (1.0 / h ** 0.9) * (1 + 0.35 * np.sin(2 * np.pi * (0.4 + 0.15 * h) * t + rng.uniform(0, 6)))
        sig += amp * np.exp(-t * (0.9 + 0.12 * h)) * np.sin(2 * np.pi * f * h * t)
    return sig * np.minimum(1, t / 0.01)


def reed(path, rng, formants=((1150, 380), (2700, 650)), vib=0.007, breath=0.04):
    """Shehnai-like double reed. path: [(freq, dur)], gliding between notes (meend)."""
    n = int(sum(d for _, d in path) * SR)
    f = np.zeros(n, np.float32)
    pos = 0
    prev = path[0][0]
    for fr, d in path:
        m = int(d * SR)
        g = min(m, int(0.07 * SR))
        seg = np.full(m, fr, np.float32)
        seg[:g] = np.linspace(prev, fr, g)
        f[pos:pos + m] = seg
        pos += m
        prev = fr
    t = _t(n)
    vibr = 1 + vib * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t / 0.6)
    phase = 2 * np.pi * np.cumsum(f * vibr) / SR
    sig = np.zeros(n, np.float32)
    for h in range(1, 22):
        fh = f.mean() * h
        w = 0.25 / h + sum(np.exp(-((fh - c) / bw) ** 2) for c, bw in formants)
        sig += (w / h ** 0.35) * np.sin(h * phase)
    sig += breath * _band(rng.standard_normal(n).astype(np.float32), 900, 4000)
    # phrase envelope: breathe in at the start, taper at the end
    return sig * _env(n, 0.09, 0.35)


def flute(path, rng):
    n = int(sum(d for _, d in path) * SR)
    f = np.concatenate([np.full(int(d * SR), fr, np.float32) for fr, d in path])[:n]
    f = np.convolve(f, np.ones(1600) / 1600, mode="same")  # soft slides
    f[:800] = path[0][0]
    f[-800:] = path[-1][0]
    t = _t(n)
    phase = 2 * np.pi * np.cumsum(f * (1 + 0.005 * np.sin(2 * np.pi * 5 * t))) / SR
    sig = np.sin(phase) + 0.18 * np.sin(2 * phase) + 0.06 * np.sin(3 * phase)
    sig += 0.07 * _band(rng.standard_normal(n).astype(np.float32), 1500, 7000)
    return sig.astype(np.float32) * _env(n, 0.15, 0.5)


def bell(f, dur=4.0):
    n = int(dur * SR)
    t = _t(n)
    sig = np.zeros(n, np.float32)
    for r, a, dcy in ((1, 1, 0.7), (2.76, 0.5, 1.2), (5.4, 0.3, 2.0), (8.93, 0.18, 3.0), (0.5, 0.35, 0.5)):
        sig += a * np.exp(-t * dcy) * np.sin(2 * np.pi * f * r * t)
    return sig * np.minimum(1, t / 0.003)


def dhol_low(rng):
    n = int(0.45 * SR)
    t = _t(n)
    f = 58 + 70 * np.exp(-t * 22)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
            + 0.15 * rng.standard_normal(n).astype(np.float32) * np.exp(-t * 60)).astype(np.float32)


def dhol_high(rng):
    n = int(0.18 * SR)
    t = _t(n)
    tone = np.sin(2 * np.pi * 420 * t) * np.exp(-t * 28)
    slap = _band(rng.standard_normal(n).astype(np.float32), 1500, 6000) * np.exp(-t * 55)
    return (0.6 * tone + 0.8 * slap).astype(np.float32)


def pad(freqs, n, t0=0.0, rate=1 / 19):
    t = _t(n) + t0
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * rate * t - np.pi / 2)
    s = np.zeros(n, np.float32)
    for f, a in freqs:
        for det in (-0.7, 0.7):
            s += a * np.sin(2 * np.pi * (f + det) * t)
    return _lowpass(s * sw, 1800)


# ------------------------------------------------------------------ sound effects
def sfx_conch(rng, dur=2.6):
    n = int(dur * SR)
    t = _t(n)
    f = 330 * (1 + 0.025 * np.minimum(1, t / 0.5)) * (1 + 0.004 * np.sin(2 * np.pi * 4.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum((1 / h ** 1.1) * (1.6 if h in (2, 3) else 1) * np.sin(h * ph) for h in range(1, 12))
    s = s + 0.25 * _band(rng.standard_normal(n).astype(np.float32), 300, 3000)
    return (s * _env(n, 0.35, 0.6)).astype(np.float32)


def sfx_ulu(rng, dur=2.4):
    out = np.zeros(int(dur * SR), np.float32)
    for v in range(3):  # three women, slightly different pitch/rate/start
        st = int(v * 0.25 * SR)
        n = len(out) - st
        t = _t(n)
        f = (880 + 90 * v) * (1 + 0.04 * np.sin(2 * np.pi * (17 + 2 * v) * t)) * (1 + 0.06 * np.minimum(1, t / 1.5))
        ph = 2 * np.pi * np.cumsum(f) / SR
        am = 0.55 + 0.45 * np.sin(2 * np.pi * (17 + 2 * v) * t)
        s = (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)) * am
        out[st:] += s * _env(n, 0.2, 0.5) * (0.8 - 0.15 * v)
    return out


def sfx_crowd(rng, dur=6.0):
    n = int(dur * SR)
    s = _band(rng.standard_normal(n).astype(np.float32), 250, 1600)
    t = _t(n)
    s *= 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.7 * t + 3 * np.sin(2 * np.pi * 0.3 * t)))
    return s / (np.abs(s).max() + 1e-9) * _env(n, 1.0, 1.5)


def sfx_fire(rng, dur=6.0):
    n = int(dur * SR)
    s = 0.3 * _lowpass(rng.standard_normal(n).astype(np.float32), 300)
    for i in rng.integers(0, n - 3000, int(dur * 14)):
        L = int(rng.integers(200, 1500))
        s[i:i + L] += rng.uniform(0.2, 1.0) * rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 6))
    return s / (np.abs(s).max() + 1e-9) * _env(n, 0.8, 1.2)


def sfx_drum_roll(rng, dur=2.0):
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    k, pos = 0, 0
    while pos < n - SR // 4:
        h = dhol_high(rng) if k % 2 else dhol_low(rng) * 0.6
        g = 0.3 + 0.7 * pos / n
        out[pos:pos + len(h)] += g * h[: n - pos]
        pos += int(SR * max(0.05, 0.16 - 0.1 * pos / n))
        k += 1
    return out


SFX = {"conch": sfx_conch, "ulu": sfx_ulu, "crowd": sfx_crowd, "fire": sfx_fire, "drum_roll": sfx_drum_roll,
       "bell": lambda rng, dur=4.0: bell(523.25, dur)}


# ------------------------------------------------------------------ ambience (long beds under a whole scene)
def _fade(x, a=1.2, r=1.5):
    return (x * _env(len(x), a, r)).astype(np.float32)


def amb_crickets(rng, dur=20.0):
    """Night insects (ঝিঁঝি): several crickets chirping at their own pulse rates over a faint hiss."""
    n = int(dur * SR)
    t = _t(n)
    out = 0.04 * _band(rng.standard_normal(n).astype(np.float32), 3000, 9000)
    for _ in range(int(rng.integers(5, 9))):
        f = rng.uniform(3800, 6200)
        rate = rng.uniform(2.2, 5.5)            # chirps per second
        pulses = rng.integers(3, 6)            # pulses inside one chirp
        ph0 = rng.uniform(0, 1)
        cyc = (t * rate + ph0) % 1.0
        gate = (cyc < pulses * 0.045) * np.sin(np.pi * cyc / 0.045) ** 2
        swell = 0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(0.03, 0.09) * t + rng.uniform(0, 6))
        out += rng.uniform(0.25, 0.8) * np.sin(2 * np.pi * f * t) * gate * swell
    return _fade(out)


def amb_wind(rng, dur=20.0):
    n = int(dur * SR)
    t = _t(n)
    w = _lowpass(rng.standard_normal(n).astype(np.float32), 500)
    g = 0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + 2 * np.sin(2 * np.pi * 0.023 * t)) ** 2
    whistle = _band(rng.standard_normal(n).astype(np.float32), 700, 1100) * g ** 3 * 0.5
    return _fade((w * (0.4 + 0.6 * g) + whistle).astype(np.float32), 2.0, 2.0)


def amb_rain(rng, dur=20.0):
    n = int(dur * SR)
    s = 0.6 * _band(rng.standard_normal(n).astype(np.float32), 400, 8000)
    for i in rng.integers(0, n - 800, int(dur * 120)):   # individual drops
        L = int(rng.integers(80, 500))
        s[i:i + L] += rng.uniform(0.1, 0.6) * rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 5))
    return _fade(s, 1.5, 1.5)


def amb_water(rng, dur=20.0):
    """River / pond lapping: slow low swells plus small bubbling."""
    n = int(dur * SR)
    t = _t(n)
    s = _lowpass(rng.standard_normal(n).astype(np.float32), 350) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.18 * t) ** 2)
    for i in rng.integers(0, n - 3000, int(dur * 6)):
        L = int(rng.integers(1200, 2800))
        f = rng.uniform(300, 900)
        tt = np.arange(L) / SR
        s[i:i + L] += 0.25 * np.sin(2 * np.pi * f * (1 + 2 * tt) * tt) * np.exp(-tt * 18)
    return _fade(s, 1.5, 1.5)


def amb_frogs(rng, dur=20.0):
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    for _ in range(int(rng.integers(3, 6))):
        f, rate = rng.uniform(180, 420), rng.uniform(0.5, 1.6)
        pos = int(rng.uniform(0, 1.5) * SR)
        while pos < n - SR:
            L = int(rng.uniform(0.12, 0.25) * SR)
            tt = np.arange(L) / SR
            croak = np.sign(np.sin(2 * np.pi * f * tt)) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * tt))
            out[pos:pos + L] += rng.uniform(0.3, 0.7) * _lowpass(croak.astype(np.float32), 1400) * _env(L, 0.01, 0.05)
            pos += int(SR / rate * rng.uniform(0.7, 1.3))
    return _fade(out)


def sfx_owl(rng, dur=3.0):
    """Two soft hoots (পেঁচা)."""
    out = np.zeros(int(dur * SR), np.float32)
    for k, (st, L, f) in enumerate([(0.0, 0.35, 420), (0.75, 0.9, 400)]):
        n = int(L * SR)
        tt = np.arange(n) / SR
        fr = f * (1 + 0.04 * np.sin(np.pi * tt / L))
        h = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.15 * rng.standard_normal(n) * 0.2
        out[int(st * SR):int(st * SR) + n] += h * np.sin(np.pi * tt / L) ** 1.5
    return out


def sfx_jackal(rng, dur=5.0):
    """Distant jackals (শেয়ালের ডাক): a few rising-falling howls overlapping."""
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    for v in range(int(rng.integers(3, 5))):
        st = int(rng.uniform(0, 1.2) * SR)
        L = min(n - st, int(rng.uniform(1.6, 3.0) * SR))
        tt = np.arange(L) / SR
        x = tt / tt[-1]
        f = rng.uniform(550, 800) * (1 + 0.6 * np.clip(np.sin(np.pi * x), 0, 1) ** 0.7) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
        out[st:st + L] += rng.uniform(0.5, 1.0) * s * np.clip(np.sin(np.pi * x), 0, 1) ** 0.8
    return _lowpass(out, 2500) * _env(n, 0.3, 0.8)


def sfx_footsteps(rng, dur=4.0, rate=1.7):
    """Footsteps on dry leaves / mud."""
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    pos = int(0.1 * SR)
    while pos < n - SR // 3:
        L = int(rng.uniform(0.12, 0.2) * SR)
        b = _band(rng.standard_normal(L).astype(np.float32), 150, 3500) * np.exp(-np.arange(L) / (L / 4))
        out[pos:pos + L] += rng.uniform(0.6, 1.0) * b
        pos += int(SR / rate * rng.uniform(0.9, 1.1))
    return out


def _jingle(rng, L):
    """One shake of a runner's spear: a handful of small brass bells, each a few inharmonic partials."""
    tt, x = np.arange(L) / SR, np.zeros(L, np.float32)
    for _ in range(7):
        p, f = int(rng.uniform(0, 0.05) * SR), rng.uniform(2300, 4300)
        for m, a in ((1, 1.0), (1.51, 0.5), (2.32, 0.3)):
            y = a * np.sin(2 * np.pi * f * m * tt[: L - p]) * np.exp(-tt[: L - p] * rng.uniform(16, 30))
            x[p:] += (rng.uniform(0.4, 1.0) * y).astype(np.float32)
    return x


def sfx_jhun(rng, dur=4.0, step=0.36):
    """The runner's bells: "jhun, jhun" on every footfall (the drawings step every 0.36 s), with a soft step."""
    n, out = int(dur * SR), np.zeros(int(dur * SR), np.float32)
    L = int(0.33 * SR)
    for i in range(int(dur / step)):
        p = int(i * step * SR)
        k = min(L, n - p)
        thud = _band(rng.standard_normal(L).astype(np.float32), 90, 700) * np.exp(-np.arange(L) / (0.03 * SR))
        out[p:p + k] += ((1.0 if i % 2 == 0 else 0.72) * _jingle(rng, L) + 1.2 * thud)[:k]
    return out


def sfx_jhun_shake(rng, dur=4.0):
    """The spear shaken overhead: the same bells, hard and fast."""
    return sfx_jhun(rng, dur, step=0.17)


def sfx_heartbeat(rng, dur=4.0, bpm=78):
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    pos = 0
    while pos < n - SR // 2:
        for off, g in ((0, 1.0), (0.16, 0.7)):
            L = int(0.12 * SR)
            tt = np.arange(L) / SR
            p0 = pos + int(off * SR)
            out[p0:p0 + L] += g * np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 30)
        pos += int(60 / bpm * SR)
    return out


def sfx_knock(rng, dur=2.0, count=3):
    """Knocks on a wooden door (দরজায় টোকা)."""
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    for k in range(count):
        p = int((0.05 + k * 0.42) * SR)
        L = int(0.09 * SR)
        tt = np.arange(L) / SR
        hit = (np.sin(2 * np.pi * 180 * tt) + 0.6 * np.sin(2 * np.pi * 420 * tt)) * np.exp(-tt * 45)
        hit += 0.3 * rng.standard_normal(L) * np.exp(-tt * 120)
        out[p:p + L] += hit
    return out


def sfx_thunder(rng, dur=5.0):
    n = int(dur * SR)
    t = _t(n)
    s = _lowpass(rng.standard_normal(n).astype(np.float32), 180)
    crack = _band(rng.standard_normal(int(0.3 * SR)).astype(np.float32), 800, 6000) * np.exp(-np.arange(int(0.3 * SR)) / (0.06 * SR))
    s[:len(crack)] += 0.8 * crack
    return (s * np.exp(-t / (dur / 2.5)) * _env(n, 0.02, 1.0)).astype(np.float32)


def sfx_dog_howl(rng, dur=3.5):
    n = int(dur * SR)
    tt = _t(n)
    x = tt / tt[-1]
    f = 480 * (1 + 0.35 * np.sin(np.pi * x)) * (1 + 0.01 * np.sin(2 * np.pi * 5 * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return _lowpass((s * np.clip(np.sin(np.pi * x), 0, 1) ** 0.6).astype(np.float32), 2200)


SFX.update({"crickets": amb_crickets, "wind": amb_wind, "rain": amb_rain, "water": amb_water, "frogs": amb_frogs,
            "owl": sfx_owl, "jackal": sfx_jackal, "footsteps": sfx_footsteps, "heartbeat": sfx_heartbeat,
            "knock": sfx_knock, "thunder": sfx_thunder, "dog_howl": sfx_dog_howl,
            "jhun": sfx_jhun, "jhun_shake": sfx_jhun_shake,
            "hut_night": amb_crickets, "morning": amb_wind, "rooster": sfx_owl})  # recorded in assets/eleven; these stand in without it
AMBIENCE = {"crickets", "wind", "rain", "water", "frogs", "hut_night", "morning"}


# ------------------------------------------------------------------ cue renderers
def _tanpura(n, sa, rng, gain=0.16):
    out = np.zeros((n, 2), np.float32)
    notes = [sa * 0.75, sa, sa, sa / 2]
    cache = {f: pluck(f, 4.5, rng) for f in set(notes)}
    pos, k = 0, 0
    while pos < n:
        p = cache[notes[k % 4]]
        e = min(n, pos + len(p))
        pan = 0.35 + 0.1 * (k % 4)
        g = gain * rng.uniform(0.85, 1)
        out[pos:e, 0] += p[: e - pos] * g * (1 - pan)
        out[pos:e, 1] += p[: e - pos] * g * pan
        k += 1
        pos += int(1.15 * SR * rng.uniform(0.97, 1.03)) + (int(0.6 * SR) if k % 4 == 0 else 0)
    return out


def _phrases(n, sa, rng, scale, phrases, inst, gap=(1.2, 2.6), gain=0.22, start=0.6):
    """Lay melodic phrases (lists of (scale degree, beats)) one after another with breaths between."""
    out = np.zeros(n, np.float32)
    pos = int(start * SR)
    i = 0
    beat = 0.42 if inst is reed else 0.5
    while pos < n - SR:
        ph = phrases[i % len(phrases)]
        path = [(sa * 2 ** (scale[d] / 12 if d >= 0 else (scale[-d] - 12) / 12) if isinstance(d, int) else sa,
                 b * beat) for d, b in ph]
        s = inst(path, rng)
        e = min(n, pos + len(s))
        out[pos:e] += gain * s[: e - pos] / (np.abs(s).max() + 1e-9)
        pos = e + int(rng.uniform(*gap) * SR)
        i += 1
    return out


def _groove(n, rng, bpm=96, gain=0.35):
    """Keherwa (8 beats): dha ge na ti | na ka dhi na  ->  low/high strokes."""
    out = np.zeros(n, np.float32)
    lo, hi = dhol_low(rng), dhol_high(rng)
    pat = ["L", "l", "h", "h", "h", "h", "L", "h"]
    step = 60 / bpm / 2
    pos, k = 0, 0
    while pos < n:
        s = pat[k % 8]
        x = lo if s == "L" else (lo * 0.5 if s == "l" else hi * rng.uniform(0.6, 1))
        e = min(n, pos + len(x))
        out[pos:e] += x[: e - pos] * rng.uniform(0.85, 1)
        k += 1
        pos += int(step * SR * rng.uniform(0.985, 1.015))
    return gain * out


def _cue(mood, n, sa, rng, t0):
    st = np.zeros((n, 2), np.float32)

    def mono(x, g=1.0, pan=0.5):
        st[:, 0] += x * g * (1 - pan) * 2 * 0.5
        st[:, 1] += x * g * pan * 2 * 0.5

    if mood == "mystery":
        mono(pad([(sa / 2, 0.5), (sa / 2 * 1.5, 0.25), (sa * 0.6, 0.12)], n, t0, 1 / 11), 0.16)
        t = _t(n)
        mono(np.sin(2 * np.pi * 48 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * t)) ** 6, 0.12)
        for k in range(int(n / SR / 3.2)):
            b = bell(sa * 2 ** (BHAIRAVI[rng.integers(4, 9)] / 12) * 2, 3.0)
            p = int((0.8 + 3.2 * k + rng.uniform(0, 0.8)) * SR)
            if p + len(b) < n:
                st[p:p + len(b), k % 2] += 0.05 * b
    elif mood == "dawn":
        st += _tanpura(n, sa, rng, 0.14)
        mono(pad([(sa / 2, 0.4), (sa, 0.25), (sa * 1.5, 0.12)], n, t0), 0.07)
        mono(_phrases(n, sa * 2, rng, BHUPALI,
                      [[(0, 2), (1, 1), (2, 3)], [(3, 1), (2, 1), (1, 2), (0, 3)], [(2, 1), (3, 1), (4, 3), (3, 1), (2, 2)]],
                      flute, gap=(2.0, 3.5), gain=0.16, start=1.2), 1.0, 0.6)
    elif mood == "festive":
        st += _tanpura(n, sa, rng, 0.10)
        g = _groove(n, rng)
        mono(g, 1.0)
        mono(_phrases(n, sa * 2, rng, MAJOR,
                      [[(4, 1), (5, 1), (4, 1), (3, 1), (2, 2), (3, 1), (2, 1), (1, 1), (0, 3)],
                       [(0, 1), (2, 1), (4, 2), (5, 1), (7, 3), (5, 1), (4, 2)],
                       [(7, 1), (6, 1), (5, 1), (4, 2), (2, 1), (3, 1), (2, 1), (1, 1), (0, 3)]],
                      reed, gap=(0.6, 1.4), gain=0.17, start=0.4), 1.0, 0.55)
    elif mood == "hush":
        t = _t(n)
        mono(pad([(sa / 2, 0.5), (sa, 0.2)], n, t0, 1 / 30) * np.linspace(1, 0.25, n), 0.09)
        mono(np.sin(2 * np.pi * sa * 4 * t) * 0.02 * np.linspace(0, 1, n), 1.0)
    elif mood == "reveal":
        t = _t(n)
        sw = np.minimum(1, t / 1.6)
        mono(pad([(sa / 2, 0.45), (sa, 0.35), (sa * 1.25, 0.2), (sa * 1.5, 0.25), (sa * 2, 0.15)], n, t0, 1 / 40) * sw, 0.2)
        b = bell(sa * 4, 5.0)
        st[: min(n, len(b)), 0] += 0.07 * b[:n]
        st[: min(n, len(b)), 1] += 0.07 * b[:n]
        st += _tanpura(n, sa, rng, 0.09)
    elif mood == "farewell":
        mono(pad([(sa / 2, 0.45), (sa * 2 ** (8 / 12) / 2, 0.2), (sa, 0.3), (sa * 1.5, 0.15)], n, t0, 1 / 15), 0.11)
        st += _tanpura(n, sa, rng, 0.09)
        mono(_phrases(n, sa * 2, rng, BHAIRAVI,
                      [[(4, 2), (5, 1), (4, 1), (3, 2), (2, 1), (1, 1), (0, 4)],
                       [(2, 1), (3, 1), (4, 3), (5, 1), (6, 2), (5, 1), (4, 4)],
                       [(7, 2), (6, 1), (5, 1), (4, 2), (3, 1), (2, 1), (1, 1), (0, 5)]],
                      reed, gap=(1.0, 2.0), gain=0.17, start=0.8), 1.0, 0.45)
    else:  # outro
        st += _tanpura(n, sa, rng, 0.13)
        mono(pad([(sa / 2, 0.4), (sa, 0.3), (sa * 1.5, 0.15)], n, t0), 0.08)
    return st


# ---------------------------------------------------------------------------
# recorded library (assets/eleven: ElevenLabs music + sound effects); procedural sounds are the fallback
ASSETS = Path(__file__).resolve().parents[1] / "assets" / "eleven"


@lru_cache(maxsize=48)
def _asset(path: str) -> np.ndarray:
    import subprocess
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return (np.frombuffer(pcm, np.int16).astype(np.float32) / 32768).reshape(-1, 2)


def _variants(folder: str, kind: str) -> list[Path]:
    d = ASSETS / folder
    return sorted(d.glob(f"{kind}_*.mp3")) + ([d / f"{kind}.mp3"] if (d / f"{kind}.mp3").exists() else [])


def _pick(files: list[Path], seed: int, salt: str) -> Path:
    """Same episode -> same choice; neighbouring episodes (seeds) -> different variants."""
    return files[seed % len(files)]  # rotation = publishing position: consecutive episodes always differ


def _fit(x: np.ndarray, n: int, rng, xf: int = int(1.2 * SR)) -> np.ndarray:
    """n samples from a recording: a random start, or looped with crossfades when it is too short."""
    if len(x) >= n + SR:
        a = int(rng.integers(0, len(x) - n))
        return x[a:a + n].copy()
    out = np.zeros((n + len(x), 2), np.float32)
    pos = 0
    while pos < n:
        seg = x.copy()
        if pos > 0:
            f = min(xf, len(seg) // 3)
            pos -= f  # overlap: the previous copy fades out while this one fades in
            ramp = np.linspace(0, 1, f)[:, None]
            out[pos:pos + f] *= 1 - ramp
            seg[:f] *= ramp
        out[pos:pos + len(seg)] += seg
        pos += len(seg)
    return out[:n]


def music_cue(mood: str, n: int, seed: int, rng, used: dict) -> np.ndarray | None:
    """Each cue of a mood takes the NEXT track of that mood (owner, Dec 2026: one 50 s track under every
    mystery scene of an episode was repetitive); the episode's rotation picks where the cycle starts, so
    neighbouring episodes still open differently."""
    files = _variants("music", mood)
    if not files:
        return None
    k = used.get(mood, -1) + 1
    used[mood] = k
    f = files[(seed + k) % len(files)]
    return _fit(_asset(str(f)), n, rng)


SIGNATURE = ASSETS / "music" / "signature.mp3"


def signature_len() -> float | None:
    """Seconds of the channel's closing theme, or None when there is none."""
    if not SIGNATURE.exists():
        return None
    return len(_asset(str(SIGNATURE))) / SR


def signature(voice_rms: float, below_db: float = 5.0) -> np.ndarray | None:
    """The channel's closing theme (owner, Dec 2026: a signature at the end of every video). Played whole from
    its first note, after the last line, a few dB under the narration's loudness so it is heard as music,
    not as a bed; peaks kept under 0.95."""
    if not SIGNATURE.exists():
        return None
    x = _asset(str(SIGNATURE))
    x = x * (voice_rms * 10 ** (-below_db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9))
    return x / max(1.0, np.abs(x).max() / 0.95)


def sound(kind: str, n: int | None, seed: int, rng, used: dict | None = None, take: str | None = None) -> np.ndarray | None:
    """A recording of KIND. Within one film (`used`) every further use takes the next recording, and once all of them
    have been heard it is played up to 6% slower or faster, so the same footsteps never come back identical.
    `take` names one exact recording."""
    files = _variants("sfx", kind)
    if not files:
        return None
    if take:
        x = _asset(str(ASSETS / "sfx" / f"{take}.mp3"))
    elif n or used is None:
        x = _asset(str(_pick(files, seed, kind)))
    else:
        k = used[kind] = used.get(kind, -1) + 1
        x = _asset(str(files[(seed + k) % len(files)]))
        if k >= len(files):
            m = int(len(x) / (1 + rng.choice([-1, 1]) * rng.uniform(0.03, 0.06)))
            at = np.linspace(0, len(x) - 1, m)
            x = np.stack([np.interp(at, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
    return _fit(x, n, rng) if n else x.copy()


def bed_shape(n: int, t0: float, levels, rng) -> np.ndarray:
    """A bed's loudness over time, so a long night never sits at one level: the scene levels (insects hush
    before a reveal, fill the silence in a hush) joined by 2.5 s ramps, times a slow swell of +-30% made of
    two sines of 11-29 s, and now and then a short lull where the crickets nearly stop."""
    t = np.arange(n) / SR
    env = np.ones(n, np.float32)
    if levels:
        pts = sorted((max(0.0, a - t0), float(g)) for a, g in levels)
        xs, ys = [], []
        for i, (a, g) in enumerate(pts):  # hold each scene's level, ramp into the next one
            xs += [a, (pts[i + 1][0] - 2.5) if i + 1 < len(pts) else t[-1] + 1]
            ys += [g, g]
        env = np.interp(t, np.maximum.accumulate(np.array(xs)), np.array(ys)).astype(np.float32)
    p1, p2 = rng.uniform(11, 19), rng.uniform(19, 29)
    sw = 1 + 0.18 * np.sin(2 * np.pi * t / p1 + rng.uniform(0, 6.3)) + 0.12 * np.sin(2 * np.pi * t / p2 + rng.uniform(0, 6.3))
    for _ in range(int(t[-1] // 70)):  # a lull every minute or so: 3-5 s down to a third
        c, w = rng.uniform(5, max(6, t[-1] - 5)), rng.uniform(1.5, 2.5)
        sw *= 1 - 0.65 * np.exp(-((t - c) / w) ** 2)
    return (env * sw).astype(np.float32)


def render_score(cues, sfx, duration, out: Path, seed=3, sa=138.59, rotation=None):
    rot = seed if rotation is None else int(rotation)
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    mix = np.zeros((n, 2), np.float32)
    xf = int(XF * SR)
    used: dict = {}
    for c in cues:
        a = max(0, int(c["t0"] * SR) - xf // 2)
        b = min(n, int(c["t1"] * SR) + xf // 2)
        if b <= a:
            continue
        rec = music_cue(c["mood"], b - a, rot, rng, used)
        if rec is not None:  # recorded music: level by loudness, kept under the voice
            seg = rec / (np.sqrt(np.mean(rec ** 2)) + 1e-9) * MUSIC_RMS
        else:
            seg = _cue(c["mood"], b - a, sa, rng, c["t0"])
            seg /= max(1e-6, np.percentile(np.abs(seg), 99.9)) / 0.5
        seg *= float(c.get("gain", 1.0))
        e = np.ones(b - a, np.float32)
        k = min(xf, (b - a) // 2)
        if a > 0:
            e[:k] = np.linspace(0, 1, k)
        if b < n:
            e[-k:] = np.linspace(1, 0, k)
        mix[a:b] += seg * e[:, None]
    heard: dict = {}
    for s in sfx:
        rec = sound(s["kind"], int(s["dur"] * SR) if (s.get("bed") or s["kind"] in AMBIENCE) and "dur" in s else None,
                    rot, rng, heard, s.get("take"))
        if rec is not None:
            x = rec.mean(1)
            if "dur" in s and not (s.get("bed") or s["kind"] in AMBIENCE):
                x = x[: int(s["dur"] * SR)]
            k = min(len(x) // 4, int(0.6 * SR))
            if k:
                x[:k] *= np.linspace(0, 1, k)
                x[-k:] *= np.linspace(1, 0, k)
        else:
            x = SFX[s["kind"]](rng, s["dur"]) if "dur" in s else SFX[s["kind"]](rng)
        if s.get("bed") or s["kind"] in AMBIENCE:  # beds are levelled by loudness (RMS), not by their peaks
            x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * float(s.get("gain", 0.09)) / 3
            x = x * bed_shape(len(x), s["t"], s.get("levels"), rng)
        else:
            x = x / (np.abs(x).max() + 1e-9) * float(s.get("gain", 0.25))
        p = int(s["t"] * SR)
        e = min(n, p + len(x))
        if p < n:
            pan = float(s.get("pan", 0.5))
            mix[p:e, 0] += x[: e - p] * (1 - pan) * 1.4
            mix[p:e, 1] += x[: e - p] * pan * 1.4
    f = int(1.0 * SR)
    mix[:f] *= np.linspace(0, 1, f)[:, None]
    mix[-int(2.5 * SR):] *= np.linspace(1, 0, int(2.5 * SR))[:, None]
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out
