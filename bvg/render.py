"""Video assembly.

1. build_timeline(): places every scene's narration on a global clock and derives
   visual windows, crossfades, subtitle cues and title/chapter card overlays.
2. render_video(): the frame at time t is a pure function of the timeline, so the
   video is cut into independent chunks rendered in parallel processes (OpenCV
   sub-pixel Ken Burns + overlays, piped to x264) and concatenated losslessly.
3. build_audio(): narration track + ducked background score, two-pass loudness
   normalisation to YouTube's -14 LUFS.
4. mux(): final MP4 (H.264 High, AAC 192k, faststart).
"""
from __future__ import annotations

import json
import logging
import math
import os
import subprocess
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from . import overlays as ov
from . import textutil as tu
from .media import loudness, probe_duration

log = logging.getLogger("bvg.render")
LEAD_IN = 0.6
TAIL = 2.8
TITLE_CARD_SECONDS = 5.5
CHAPTER_CARD_SECONDS = 3.6
BN_NUM = ["প্রথম", "দ্বিতীয়", "তৃতীয়", "চতুর্থ", "পঞ্চম", "ষষ্ঠ", "সপ্তম", "অষ্টম", "নবম", "দশম"]


# ---------------------------------------------------------------------------
# timeline
# ---------------------------------------------------------------------------
def build_timeline(script: dict, cfg, workdir: Path) -> dict:
    v = cfg["video"]
    W, H, gap, xf = v["width"], v["height"], v["scene_gap_seconds"], v["crossfade_seconds"]
    ovdir = workdir / "overlays"
    ovdir.mkdir(parents=True, exist_ok=True)

    t = LEAD_IN
    scenes = []
    for s in script["scenes"]:
        d = s["audio"]["duration"]
        scenes.append({"id": s["id"], "image": s["image"]["path"], "camera": s["camera"],
                       "start": t, "end": t + d, "chapter": s["chapter"], "wav": s["audio"]["wav"],
                       "sentences": s["audio"]["sentences"]})
        t += d + gap
    total = scenes[-1]["end"] + TAIL
    for i, s in enumerate(scenes):
        s["vis_start"] = 0.0 if i == 0 else (scenes[i - 1]["end"] + s["start"]) / 2
    for i, s in enumerate(scenes):
        s["vis_end"] = total if i == len(scenes) - 1 else scenes[i + 1]["vis_start"]
        s["move_start"], s["move_end"] = s["vis_start"] - xf / 2, s["vis_end"] + xf / 2

    # subtitle cues
    cues = []
    if v.get("burn_subtitles", True):
        max_chars = 40
        for s in scenes:
            for sent in s["sentences"]:
                text = tu.clean_narration(sent["text"]) if sent["text"].strip() else ""
                if not text:
                    continue
                pieces = tu.chunk_for_subtitles(text, max_chars * 2)
                total_chars = sum(len(p) for p in pieces)
                st, dur = s["start"] + sent["start"], max(0.3, sent["end"] - sent["start"])
                for p in pieces:
                    pd = dur * len(p) / total_chars
                    cues.append({"start": st, "end": st + pd, "text": tu.wrap_two_lines(p, max_chars)})
                    st += pd
        # close tiny gaps between cues of the same scene so subtitles don't flicker
        for a, b in zip(cues, cues[1:]):
            if 0 < b["start"] - a["end"] < 0.45:
                a["end"] = b["start"]
        for i, c in enumerate(cues):
            img = ov.subtitle_image(c["text"], int(W * 0.9), size=int(H * 0.052))
            path = ovdir / f"sub_{i:04d}.png"
            img.save(path)
            c.update({"path": str(path), "x": (W - img.width) // 2, "y": H - img.height - int(H * 0.045)})

    # cards
    cards = []
    if v.get("chapter_cards", True):
        th = script.get("thumbnail", {})
        sub = th.get("ribbon")
        img = ov.title_card(script["title_bn"].split("|")[0].strip(), sub, W)
        if img.width > W * 0.9:
            img = img.resize((int(W * 0.9), int(img.height * W * 0.9 / img.width)))
        p = ovdir / "title.png"
        img.save(p)
        cards.append({"path": str(p), "start": LEAD_IN + 0.4, "end": LEAD_IN + 0.4 + TITLE_CARD_SECONDS,
                      "x": (W - img.width) // 2, "y": int(H * 0.06)})
        seen = set()
        for s in scenes:
            ch = s["chapter"]
            if ch in seen or ch == 0:
                seen.add(ch)
                continue
            seen.add(ch)
            label = f"{BN_NUM[ch] if ch < len(BN_NUM) else tu.to_bengali_digits(str(ch + 1))} অধ্যায়"
            img = ov.chapter_card(label, script["chapters"][ch]["title_bn"], seed=ch)
            p = ovdir / f"chapter_{ch}.png"
            img.save(p)
            cards.append({"path": str(p), "start": s["start"] + 0.2, "end": s["start"] + 0.2 + CHAPTER_CARD_SECONDS,
                          "x": int(W * 0.03), "y": int(H * 0.06)})

    chapters = []
    seen = set()
    for s in scenes:
        if s["chapter"] not in seen:
            seen.add(s["chapter"])
            chapters.append({"title_bn": script["chapters"][s["chapter"]]["title_bn"],
                             "start": 0.0 if not chapters else s["vis_start"]})
    tl = {"W": W, "H": H, "fps": v["fps"], "xf": xf, "total": total, "scenes": scenes, "cues": cues,
          "cards": cards, "chapters": chapters, "vignette": v.get("vignette", True),
          "has_music": bool(cfg["music"].get("enabled", True))}
    (workdir / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    return tl


# ---------------------------------------------------------------------------
# frame synthesis (runs inside worker processes)
# ---------------------------------------------------------------------------
_IMG_CACHE: dict = {}
_OV_CACHE: dict = {}
_VIG = None


def _img(path):
    if path not in _IMG_CACHE:
        if len(_IMG_CACHE) > 6:
            _IMG_CACHE.pop(next(iter(_IMG_CACHE)))
        _IMG_CACHE[path] = cv2.imread(path, cv2.IMREAD_COLOR)
    return _IMG_CACHE[path]


def _ov(path):
    if path not in _OV_CACHE:
        if len(_OV_CACHE) > 40:
            _OV_CACHE.pop(next(iter(_OV_CACHE)))
        rgba = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        bgr = rgba[..., :3].astype(np.float32)
        a = rgba[..., 3:4].astype(np.float32) / 255.0
        _OV_CACHE[path] = (bgr, a)
    return _OV_CACHE[path]


def _ease(p):
    return 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, p)))


def camera_rect(camera: str, p: float, sw: int, sh: int):
    """Return (x0, y0, rect_w) in source pixels for progress p in [0,1]."""
    e = 0.25 * p + 0.75 * _ease(p)  # mostly eased, never fully stopped
    zmax = 1.17
    if camera == "zoom_in":
        z = 1.0 + (zmax - 1.0) * e
        fx, fy = 0.5, 0.45
    elif camera == "zoom_out":
        z = zmax - (zmax - 1.0) * e
        fx, fy = 0.5, 0.45
    else:
        z = 1.14
        fx = {"pan_left": 1 - e, "pan_right": e}.get(camera, 0.5)
        fy = {"pan_up": 1 - e, "pan_down": e}.get(camera, 0.45)
    rw, rh = sw / z, sh / z
    x0 = (sw - rw) * fx
    y0 = (sh - rh) * fy
    return x0, y0, rw


def _scene_frame(scene, t, W, H):
    src = _img(scene["image"])
    sh, sw = src.shape[:2]
    p = (t - scene["move_start"]) / max(1e-3, scene["move_end"] - scene["move_start"])
    x0, y0, rw = camera_rect(scene["camera"], p, sw, sh)
    k = W / rw
    M = np.array([[k, 0, -k * x0], [0, k, -k * y0]], np.float32)
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def _blend_overlay(frame, path, x, y, alpha_mul):
    bgr, a = _ov(path)
    h, w = bgr.shape[:2]
    H, W = frame.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sb = bgr[y0 - y:y1 - y, x0 - x:x1 - x]
    sa = a[y0 - y:y1 - y, x0 - x:x1 - x] * alpha_mul
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi * (1 - sa) + sb * sa).astype(np.uint8)


def frame_at(tl, t):
    global _VIG
    W, H, xf = tl["W"], tl["H"], tl["xf"]
    scenes = tl["scenes"]
    i = next((k for k, s in enumerate(scenes) if s["vis_start"] <= t < s["vis_end"]), len(scenes) - 1)
    s = scenes[i]
    frame = _scene_frame(s, t, W, H)
    # crossfade around the boundaries
    if i + 1 < len(scenes) and t > s["vis_end"] - xf / 2:
        a = (t - (s["vis_end"] - xf / 2)) / xf
        frame = cv2.addWeighted(frame, 1 - a, _scene_frame(scenes[i + 1], t, W, H), a, 0)
    elif i > 0 and t < s["vis_start"] + xf / 2:
        a = 0.5 + (t - s["vis_start"]) / xf
        frame = cv2.addWeighted(_scene_frame(scenes[i - 1], t, W, H), 1 - a, frame, a, 0)
    if tl.get("vignette"):
        if _VIG is None or _VIG.shape[:2] != (H, W):
            _VIG = ov.vignette(W, H)
        frame = cv2.multiply(frame, _VIG, scale=1 / 255.0)
    for c in tl["cards"]:
        if c["start"] <= t < c["end"]:
            fade = min(1.0, (t - c["start"]) / 0.5, (c["end"] - t) / 0.5)
            _blend_overlay(frame, c["path"], c["x"], c["y"], fade)
    for c in tl["cues"]:
        if c["start"] <= t < c["end"]:
            fade = min(1.0, (t - c["start"]) / 0.12, (c["end"] - t) / 0.12)
            _blend_overlay(frame, c["path"], c["x"], c["y"], fade)
            break
    # fade in from / out to black
    g = min(1.0, t / 0.8, (tl["total"] - t) / 1.6)
    if g < 1.0:
        frame = (frame.astype(np.float32) * max(0.0, g)).astype(np.uint8)
    return frame


def _render_chunk(args):
    tl_path, idx, f0, f1, out, crf, preset = args
    tl = json.loads(Path(tl_path).read_text())
    W, H, fps = tl["W"], tl["H"], tl["fps"]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
           "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", str(fps * 2), "-threads", "2",
           "-x264-params", "log-level=error", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for f in range(f0, f1):
            proc.stdin.write(frame_at(tl, f / fps).tobytes())
    finally:
        proc.stdin.close()
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"x264 failed on chunk {idx}")
    return out


def render_video(tl: dict, cfg, workdir: Path) -> Path:
    v = cfg["video"]
    fps = tl["fps"]
    n_frames = int(round(tl["total"] * fps))
    chunk = fps * 12
    jobs = []
    cdir = workdir / "chunks"
    cdir.mkdir(exist_ok=True)
    for old in cdir.glob("*.mp4"):
        old.unlink()
    for idx, f0 in enumerate(range(0, n_frames, chunk)):
        jobs.append((str(workdir / "timeline.json"), idx, f0, min(n_frames, f0 + chunk),
                     str(cdir / f"c{idx:04d}.mp4"), v["crf"], v["x264_preset"]))
    workers = v.get("workers") or os.cpu_count() or 2
    log.info("rendering %d frames in %d chunks with %d workers", n_frames, len(jobs), workers)
    with ProcessPoolExecutor(workers) as ex:
        outs = list(ex.map(_render_chunk, jobs))
    lst = workdir / "chunks.txt"
    lst.write_text("".join(f"file '{Path(o).resolve()}'\n" for o in outs))
    video = workdir / "video_only.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(video)], check=True)
    for o in outs:
        Path(o).unlink(missing_ok=True)
    return video


# ---------------------------------------------------------------------------
# audio
# ---------------------------------------------------------------------------
def _read_wav(path):
    with wave.open(path) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return data, w.getframerate()


def build_narration(tl: dict, workdir: Path) -> Path:
    sr = 48000
    buf = np.zeros(int(tl["total"] * sr) + sr, np.float32)
    for s in tl["scenes"]:
        data, r = _read_wav(s["wav"])
        assert r == sr
        i = int(s["start"] * sr)
        buf[i:i + len(data)] += data[: len(buf) - i]
    buf = buf[: int(tl["total"] * sr)]
    out = workdir / "narration.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
    return out


def build_audio(tl: dict, cfg, workdir: Path, music: Path | None) -> Path:
    narr = build_narration(tl, workdir)
    a = cfg["audio"]
    voice_chain = ("highpass=f=70,"
                   "equalizer=f=3000:t=q:w=1.2:g=2,"  # presence
                   "acompressor=threshold=-20dB:ratio=3:attack=10:release=200:makeup=2,"
                   "aformat=channel_layouts=stereo")
    premix = workdir / "premix.wav"
    if music:
        fc = (f"[0:a]{voice_chain},asplit=2[v][sc];"
              f"[1:a]volume={cfg['music']['volume_db']}dB[m];"
              "[m][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=600[md];"
              "[v][md]amix=inputs=2:duration=first:normalize=0[out]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(narr), "-i", str(music),
               "-filter_complex", fc, "-map", "[out]", "-ar", "48000", str(premix)]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(narr), "-af", voice_chain, str(premix)]
    subprocess.run(cmd, check=True)
    m = loudness(premix)
    final = workdir / "audio.wav"
    ln = (f"loudnorm=I={a['target_lufs']}:TP={a['true_peak']}:LRA=11:"
          f"measured_I={m['lufs']}:measured_TP={m['true_peak']}:measured_LRA={m['lra']}:"
          f"measured_thresh={m['thresh']}:offset={m['offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(premix), "-af", ln, "-ar", "48000",
                    str(final)], check=True)
    return final


def mux(video: Path, audio: Path, out: Path) -> Path:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    return out


def write_srt(tl: dict, script: dict, out: Path) -> Path:
    """Caption file for YouTube (built from TTS sentence timings, independent of burn-in)."""
    def ts(x):
        h, rem = divmod(x, 3600)
        m, s = divmod(rem, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"

    n, lines = 0, []
    for s in tl["scenes"]:
        for sent in s["sentences"]:
            text = tu.clean_narration(sent["text"])
            if not text:
                continue
            pieces = tu.chunk_for_subtitles(text, 80)
            chars = sum(len(p) for p in pieces)
            st = s["start"] + sent["start"]
            dur = max(0.3, sent["end"] - sent["start"])
            for piece in pieces:
                n += 1
                pd = dur * len(piece) / chars
                lines.append(f"{n}\n{ts(st)} --> {ts(st + pd)}\n{piece}\n")
                st += pd
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def total_duration(path: Path) -> float:
    return probe_duration(path)
