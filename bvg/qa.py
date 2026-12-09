"""Automated quality gates. Each check returns Finding objects; the pipeline maps
failing findings to repair actions and loops until everything passes (or the
retry budget is exhausted, in which case upload is blocked)."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path

from PIL import Image

from . import textutil as tu
from .images import check_image, hamming
from .media import detect, loudness, probe


@dataclass
class Finding:
    area: str
    check: str
    ok: bool
    detail: str = ""
    severity: str = "fail"  # fail blocks upload; warn is reported only
    action: str | None = None
    targets: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


def _f(area, check, ok, detail="", severity="fail", action=None, targets=None):
    return Finding(area, check, bool(ok), detail, severity, action, targets or [])


# ---------------------------------------------------------------------------
def check_script(script, cfg) -> list[Finding]:
    sc, v = cfg["script"], cfg["video"]
    out = []
    words = sum(tu.word_count(s["narration_bn"]) for s in script["scenes"])
    est_min = words / sc["words_per_second"] / 60
    lo, hi = v["target_minutes"] * 0.8, v["max_minutes"]
    out.append(_f("script", "length", lo <= est_min <= hi,
                  f"{words} words ≈ {est_min:.1f} min (want {lo:.1f}-{hi})",
                  action="expand" if est_min < lo else None))
    bad = [s["id"] for s in script["scenes"] if tu.bengali_ratio(s["narration_bn"]) < 0.97]
    out.append(_f("script", "pure_bengali", not bad, f"scenes with Latin text: {bad}", action="revise",
                  targets=[{"scene": i, "problem": "contains English/Latin text",
                            "instruction": "write it entirely in Bengali script"} for i in bad]))
    sents = [x for s in script["scenes"] for x in tu.sentences(s["narration_bn"]) if len(x) > 25]
    dups = [k for k, c in Counter(sents).items() if c > 1]
    dup_ids = sorted({s["id"] for s in script["scenes"] for d in dups if d in s["narration_bn"]})[1:]
    out.append(_f("script", "no_repetition", not dups, f"{len(dups)} repeated sentences", action="revise",
                  targets=[{"scene": i, "problem": "repeats an earlier sentence",
                            "instruction": "replace with new information that advances the story"}
                           for i in dup_ids]))
    sim_targets = []
    sc_list = [s for s in script["scenes"] if not s.get("outro")]
    for i, s in enumerate(sc_list):
        for prev in sc_list[max(0, i - 8):i]:
            v = tu.overlap(s["narration_bn"], prev["narration_bn"])
            if v >= 0.22:
                sim_targets.append({"scene": s["id"], "problem": f"repeats scene {prev['id']} (overlap {v:.2f})",
                                    "instruction": "replace with NEW story content that moves forward, or return "
                                                   "an empty narration_bn to delete this redundant scene"})
                break
    out.append(_f("script", "no_near_repeats", not sim_targets,
                  f"near-repeat scenes {[t['scene'] for t in sim_targets]}", action="revise", targets=sim_targets))
    long_ = [s["id"] for s in script["scenes"] if tu.word_count(s["narration_bn"]) > sc["scene_words_max"] * 1.6]
    out.append(_f("script", "scene_length", not long_, f"over-long scenes {long_}", severity="warn"))
    missing = [s["id"] for s in script["scenes"] if not s.get("image_prompt_en")]
    out.append(_f("script", "image_prompts", not missing, f"missing prompts {missing}"))
    title = script.get("title_bn", "")
    out.append(_f("script", "title", 10 <= len(title) <= 100, f"title length {len(title)}"))
    crit = script.get("critique") or {}
    if crit:
        score = float(crit.get("overall", 0))
        out.append(_f("script", "editor_score", score >= sc["min_quality_score"],
                      f"LLM editor score {score}/10 – {crit.get('summary', '')}",
                      severity="warn" if script.get("revision_rounds", 0) >= sc["max_revision_rounds"] else "fail",
                      action="revise", targets=crit.get("issues", [])))
    return out


def check_audio_scenes(script, cfg) -> list[Finding]:
    out = []
    bad, slow, fast, fallback = [], [], [], []
    for s in script["scenes"]:
        a = s.get("audio")
        if not a or a["duration"] < 0.8:
            bad.append(s["id"])
            continue
        cps = len(s["narration_bn"]) / a["duration"]  # characters per second
        if cps < 6:
            slow.append(s["id"])
        elif cps > 22:
            fast.append(s["id"])
        if a.get("engine") != "edge":
            fallback.append(s["id"])
    out.append(_f("audio", "scene_audio_present", not bad, f"missing/short audio {bad}", action="retts", targets=bad))
    out.append(_f("audio", "speech_rate", not (slow or fast), f"too slow {slow}, too fast {fast}",
                  action="retts", targets=slow + fast))
    out.append(_f("audio", "neural_voice", not fallback, f"gTTS fallback used for {fallback}",
                  severity="warn", action="retts", targets=fallback))
    return out


def check_images(script, cfg) -> list[Finding]:
    out = []
    failing, placeholder = [], []
    hashes = []
    for s in script["scenes"]:
        im = s.get("image")
        if not im or not Path(im["path"]).exists():
            failing.append(s["id"])
            continue
        if im["provider"] == "placeholder":
            placeholder.append(s["id"])
        probs = check_image(Image.open(im["path"]).convert("RGB")) + im.get("vision_problems", [])
        if probs:
            failing.append(s["id"])
        hashes.append((s["id"], im["hash"]))
    dups = []
    for i in range(len(hashes)):
        for j in range(i + 1, min(len(hashes), i + 6)):  # neighbours matter most visually
            if hamming(hashes[i][1], hashes[j][1]) <= 4:
                dups.append(hashes[j][0])
    out.append(_f("images", "image_quality", not failing, f"bad images {failing}", action="regen_images",
                  targets=failing))
    out.append(_f("images", "no_placeholders", not placeholder, f"placeholder images {placeholder}",
                  action="regen_images", targets=placeholder))
    out.append(_f("images", "variety", not dups, f"near-duplicate neighbours {sorted(set(dups))}",
                  severity="warn", action="regen_images", targets=sorted(set(dups))))
    providers = Counter(s["image"]["provider"] for s in script["scenes"] if s.get("image"))
    out.append(_f("images", "providers", True, dict(providers).__repr__(), severity="warn"))
    return out


def check_video(path: Path, tl: dict, cfg) -> list[Finding]:
    v, a = cfg["video"], cfg["audio"]
    out = []
    info = probe(path)
    vs = [s for s in info["streams"] if s["codec_type"] == "video"]
    as_ = [s for s in info["streams"] if s["codec_type"] == "audio"]
    out.append(_f("video", "streams", len(vs) == 1 and len(as_) == 1, f"{len(vs)} video / {len(as_)} audio"))
    if not vs or not as_:
        return out
    vs, as_ = vs[0], as_[0]
    out.append(_f("video", "resolution", (vs["width"], vs["height"]) == (v["width"], v["height"]),
                  f"{vs['width']}x{vs['height']}"))
    num, den = map(int, vs["r_frame_rate"].split("/"))
    out.append(_f("video", "fps", abs(num / den - v["fps"]) < 0.01, f"{num / den:.2f} fps"))
    out.append(_f("video", "codec", vs["codec_name"] == "h264" and vs.get("pix_fmt") == "yuv420p"
                  and as_["codec_name"] == "aac", f"{vs['codec_name']}/{vs.get('pix_fmt')} + {as_['codec_name']}"))
    dur = float(info["format"]["duration"])
    out.append(_f("video", "duration", v["min_minutes"] * 60 <= dur <= v["max_minutes"] * 60,
                  f"{dur / 60:.2f} min (allowed {v['min_minutes']}-{v['max_minutes']})"))
    vdur, adur = float(vs.get("duration", dur)), float(as_.get("duration", dur))
    out.append(_f("video", "av_sync", abs(vdur - adur) < 0.25, f"video {vdur:.2f}s vs audio {adur:.2f}s"))

    # black frames (fades at the very start/end are expected)
    log = detect(path, vfilter="blackdetect=d=0.5:pix_th=0.08")
    blacks = [(float(m.group(1)), float(m.group(2))) for m in
              re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    blacks = [b for b in blacks if b[0] > 1.0 and b[1] < dur - 2.0]
    culprit = [s["id"] for s in tl["scenes"] for b in blacks if s["vis_start"] <= b[0] < s["vis_end"]]
    out.append(_f("video", "no_black_segments", not blacks, f"{blacks}", action="regen_images", targets=culprit))
    # frozen video (Ken Burns should keep everything moving)
    log = detect(path, vfilter="freezedetect=n=0.0005:d=4")
    freezes = re.findall(r"freeze_start: ([\d.]+)", log)
    freezes = [float(x) for x in freezes if 1.0 < float(x) < dur - 4]
    out.append(_f("video", "no_frozen_video", not freezes, f"freeze at {freezes}", severity="warn"))

    # loudness
    lo = loudness(path)
    out.append(_f("audio", "loudness", abs(lo["lufs"] - a["target_lufs"]) <= 1.0,
                  f"{lo['lufs']:.1f} LUFS (target {a['target_lufs']})", action="renorm"))
    out.append(_f("audio", "true_peak", lo["true_peak"] <= -0.5, f"{lo['true_peak']:.1f} dBTP", action="renorm"))
    # long silences inside narration
    log = detect(path, afilter="silencedetect=n=-45dB:d=2.5")
    sil = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    sil = [x for x in sil if 1.0 < x < dur - 4]
    out.append(_f("audio", "no_dead_air", not sil, f"silences at {sil}", severity="warn"))

    # music bed balance (voice vs music-only moments)
    if tl.get("has_music"):
        bal = music_balance(path, tl)
        if bal is not None:
            out.append(_f("audio", "music_balance", 16 <= bal <= 26,
                          f"music bed {bal:.1f} dB under the voice (want 16-26)", action="remix",
                          targets=[round(bal, 1)]))
    # subtitles fit the frame
    wide = [c["text"] for c in tl["cues"] if Image.open(c["path"]).width > v["width"] * 0.92]
    out.append(_f("video", "subtitle_fit", not wide, f"{len(wide)} subtitles too wide", severity="warn"))
    return out


def music_balance(path: Path, tl: dict) -> float | None:
    """dB difference between narration and the music-only tail/pauses."""
    import subprocess

    import numpy as np

    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    sr = 16000

    def db(y):
        return 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9) if len(y) else None

    sc = tl["scenes"]
    speech = [db(x[int((q["start"] + 0.4) * sr):int((q["end"] - 0.3) * sr)]) for q in sc if q["end"] - q["start"] > 1.5]
    tail = db(x[int((sc[-1]["end"] + 0.3) * sr):int((tl["total"] - 1.7) * sr)])
    if not speech or tail is None:
        return None
    return float(np.median(speech) - tail)


def check_thumbnail(path: Path) -> list[Finding]:
    im = Image.open(path)
    size = path.stat().st_size
    return [
        _f("thumbnail", "dimensions", im.size == (1280, 720), f"{im.size}"),
        _f("thumbnail", "file_size", size < 2_000_000, f"{size / 1e6:.2f} MB"),
        _f("thumbnail", "visual", not check_image(im.convert("RGB")), str(check_image(im.convert("RGB")))),
    ]


def check_metadata(meta: dict) -> list[Finding]:
    tags_len = sum(len(t) + (2 if " " in t else 0) for t in meta["tags"]) + max(0, len(meta["tags"]) - 1)
    bad_chars = [c for c in "<>" if c in meta["title"] + meta["description"]]
    return [
        _f("metadata", "title_length", 1 <= len(meta["title"]) <= 100, f"{len(meta['title'])} chars"),
        _f("metadata", "description_length", len(meta["description"].encode()) <= 5000 * 3 and
           len(meta["description"]) <= 5000, f"{len(meta['description'])} chars"),
        _f("metadata", "tags_length", tags_len <= 500, f"{tags_len} chars"),
        _f("metadata", "no_angle_brackets", not bad_chars, "YouTube rejects < and >"),
        _f("metadata", "chapters", "00:00 " in meta["description"],
           "chapter timestamps present", severity="warn"),
    ]


def summarize(findings: list[Finding]) -> dict:
    fails = [f for f in findings if not f.ok and f.severity == "fail"]
    warns = [f for f in findings if not f.ok and f.severity == "warn"]
    return {"passed": not fails, "fail_count": len(fails), "warn_count": len(warns),
            "checks": [f.to_dict() for f in findings]}
