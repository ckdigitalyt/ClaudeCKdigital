"""Narration with Microsoft Edge neural voices (edge-tts, free), gTTS as fallback.

Each scene is synthesised separately so scene timing is exact; sentence boundary
events give accurate subtitle timing.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import subprocess
from pathlib import Path

from . import textutil as tu
from .media import probe_duration

log = logging.getLogger("bvg.tts")


async def _edge(text, voice, rate, pitch, mp3: Path):
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="SentenceBoundary")
    bounds = []
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] in ("SentenceBoundary", "WordBoundary"):
                bounds.append({
                    "start": ch["offset"] / 1e7,
                    "end": (ch["offset"] + ch["duration"]) / 1e7,
                    "text": ch["text"],
                })
    return bounds


def _gtts(text, mp3: Path):
    from gtts import gTTS

    gTTS(text=text, lang="bn").save(str(mp3))
    return []


def _to_wav(src: Path, dst: Path):
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "48000",
         "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                "silenceremove=start_periods=1:start_threshold=-50dB,areverse",
         str(dst)],
        check=True,
    )


def _estimate_bounds(text: str, duration: float):
    """Proportional sentence timing when the engine gives no boundaries."""
    sents = tu.sentences(text) or [text]
    total = sum(len(s) for s in sents)
    t, out = 0.0, []
    for s in sents:
        d = duration * len(s) / total
        out.append({"start": t, "end": t + d, "text": s})
        t += d
    return out


async def _synth_scene(scene, cfg, outdir: Path, sem: asyncio.Semaphore):
    tcfg = cfg["tts"]
    text = scene["narration_bn"]
    key = hashlib.sha1(f"{text}|{tcfg['voice']}|{tcfg['rate']}|{tcfg['pitch']}".encode()).hexdigest()[:16]
    # content-addressed cache: survives scene renumbering when the script is expanded
    wav, meta = outdir / f"tts_{key}.wav", outdir / f"tts_{key}.json"
    if wav.exists() and meta.exists():
        return json.loads(meta.read_text())
    mp3 = wav.with_suffix(".mp3")
    engine, bounds = "edge", []
    async with sem:
        for attempt in range(4):
            try:
                bounds = await _edge(text, tcfg["voice"], tcfg["rate"], tcfg["pitch"], mp3)
                if mp3.stat().st_size < 2000:
                    raise RuntimeError("edge-tts returned no audio")
                break
            except Exception as e:  # noqa: BLE001
                log.warning("edge-tts scene %s attempt %d: %s", scene["id"], attempt + 1, e)
                await asyncio.sleep(3 * (attempt + 1))
        else:
            engine = "gtts"
            await asyncio.to_thread(_gtts, text, mp3)
    await asyncio.to_thread(_to_wav, mp3, wav)
    raw_dur = probe_duration(mp3)
    dur = probe_duration(wav)
    # silenceremove trims leading silence: shift boundaries accordingly
    lead = max(0.0, (bounds[0]["start"] if bounds else 0.0))
    lead = min(lead, max(0.0, raw_dur - dur))
    bounds = [{**b, "start": max(0.0, b["start"] - lead), "end": min(dur, b["end"] - lead)} for b in bounds]
    if not bounds:
        bounds = _estimate_bounds(text, dur)
    info = {"wav": str(wav), "duration": dur, "engine": engine, "sentences": bounds}
    meta.write_text(json.dumps(info, ensure_ascii=False))
    mp3.unlink(missing_ok=True)
    return info


def synthesize(script, cfg, outdir: Path, only_ids: set[int] | None = None):
    outdir.mkdir(parents=True, exist_ok=True)

    async def run():
        sem = asyncio.Semaphore(4)
        scenes = [s for s in script["scenes"] if only_ids is None or s["id"] in only_ids]
        results = await asyncio.gather(*[_synth_scene(s, cfg, outdir, sem) for s in scenes])
        for s, r in zip(scenes, results):
            s["audio"] = r

    asyncio.run(run())
