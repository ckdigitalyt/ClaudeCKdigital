"""End-to-end orchestration with build -> test -> repair loops.

    topic -> script (+ editor critique / revision loop)
          -> narration (+ speech QA / re-synthesis loop)
          -> illustrations (+ image QA / regeneration loop)
          -> render (+ technical video/audio QA / repair loop)
          -> thumbnail + metadata QA -> report -> upload (only if every gate passed)
"""
from __future__ import annotations

import datetime as dt
import json
import logging
import re
import subprocess
from pathlib import Path

from . import qa
from . import script as scr
from . import topics
from .config import ROOT
from .images import generate_images
from .llm import LLM
from .music import make_music
from .render import build_audio, build_timeline, mux, render_video, write_srt
from .thumbnail import make_thumbnail
from .tts import synthesize

log = logging.getLogger("bvg.pipeline")


def _save(script, work: Path):
    (work / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")


def _fails(findings):
    return [f for f in findings if not f.ok and f.severity == "fail"]


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower())[:40].strip("-") or "video"


# ---------------------------------------------------------------------------
def drop_repeats(script, cfg, report: dict) -> None:
    """Remove scenes that still paraphrase an earlier one after the editor loop."""
    for _ in range(4):
        f = next(x for x in qa.check_script(script, cfg) if x.check == "no_near_repeats")
        if f.ok:
            return
        drop = {t["scene"] for t in f.targets}
        log.info("removing near-repeat scenes the editor could not fix: %s", sorted(drop))
        report.setdefault("removed_repeats", []).append(sorted(drop))
        script["scenes"] = [s for s in script["scenes"] if s["id"] not in drop]
        scr.normalise_scenes(script, cfg)


def fix_latin(llm, script, cfg, report: dict) -> None:
    """Rewrite scenes that still contain English/Latin words into pure Bengali (delete if impossible)."""
    from . import textutil as tu

    for s in list(script["scenes"]):
        if tu.bengali_ratio(s["narration_bn"]) >= 0.97:
            continue
        prompt = ("Rewrite this Bengali narration so it is written ENTIRELY in Bengali script: replace every "
                  "English/Latin word with its natural Bengali equivalent, keep meaning and length.\n"
                  f"{s['narration_bn']}\nReturn JSON: {{\"narration_bn\": \"...\"}}")

        def ok(o):
            assert tu.bengali_ratio(o.get("narration_bn", "")) >= 0.97

        try:
            s["narration_bn"] = tu.clean_narration(
                llm.complete(prompt, scr.SYSTEM, json_mode=True, temperature=0.2, validate=ok)["narration_bn"])
            report.setdefault("latin_fixed", []).append(s["id"])
        except Exception as e:  # noqa: BLE001
            log.warning("could not fix Latin text in scene %s (%s); removing it", s["id"], e)
            script["scenes"].remove(s)
    scr.normalise_scenes(script, cfg)


def stage_script(llm, cfg, work: Path, topic: str | None, report: dict) -> dict:
    path = work / "script.json"
    if path.exists():
        script = json.loads(path.read_text(encoding="utf-8"))
        log.info("resuming script %s", script["title_bn"])
    else:
        t = topics.pick_topic(llm, topic)
        log.info("topic: %s", t)
        script = scr.generate_script(llm, t, cfg)
        script["revision_rounds"] = 0
        _save(script, work)
    sc = cfg["script"]
    history = report.setdefault("script_rounds", [])
    best = None  # (score, scenes) – revisions must not make the script worse
    while not script.get("script_locked"):
        try:
            script["critique"] = scr.critique(llm, script)
        except Exception as e:  # noqa: BLE001 - the editor is advisory; never crash the run
            log.warning("critique failed: %s", e)
            script["critique"] = {"overall": 0, "issues": [], "summary": f"critique unavailable: {e}"}
        score = float(script["critique"].get("overall", 0) or 0)
        if best is None or score > best[0]:
            best = (score, json.loads(json.dumps(script["scenes"])), script["critique"])
        findings = qa.check_script(script, cfg)
        fails = _fails(findings)
        history.append({"round": script["revision_rounds"], "score": score,
                        "scores": script["critique"].get("scores"), "failing": [f.check for f in fails]})
        log.info("script round %d: editor %.1f (best %.1f), failing %s", script["revision_rounds"], score,
                 best[0], [f.check for f in fails])
        if not fails or script["revision_rounds"] >= sc["max_revision_rounds"]:
            break
        try:
            targets = []
            for f in fails:
                if f.action == "expand":
                    missing = cfg["video"]["target_minutes"] * 60 * sc["words_per_second"] - scr.total_words(script)
                    scr.expand(llm, script, cfg, int(missing))
                    scr.normalise_scenes(script, cfg)
                elif f.action == "revise":
                    targets.extend(f.targets)
            if targets:
                seen, uniq = set(), []
                for t in targets:
                    if t.get("scene") not in seen:
                        seen.add(t.get("scene"))
                        uniq.append(t)
                n = scr.revise(llm, script, uniq[:12])
                log.info("revised %d scenes", n)
                scr.normalise_scenes(script, cfg)
        except Exception as e:  # noqa: BLE001
            log.warning("revision round failed (%s); keeping best version so far", e)
            script["revision_rounds"] = sc["max_revision_rounds"]
            continue
        script["revision_rounds"] += 1
        _save(script, work)
    if best and float(script["critique"].get("overall", 0) or 0) < best[0]:
        log.info("reverting to best-scoring script version (%.1f)", best[0])
        script["scenes"], script["critique"] = best[1], best[2]
        scr.normalise_scenes(script, cfg)
    # last-resort repairs (the length gate later adds fresh scenes if this shortens the video)
    fix_latin(llm, script, cfg, report)
    drop_repeats(script, cfg, report)
    if not any(s.get("outro") for s in script["scenes"]):
        scr.add_outro(script, cfg)
        scr.normalise_scenes(script, cfg)
    if not script.get("prompts_refined"):
        n = scr.refine_image_prompts(llm, script)
        log.info("refined %d image prompts", n)
        script["prompts_refined"] = True
    script["script_locked"] = True
    _save(script, work)
    report["script_findings"] = [f.to_dict() for f in qa.check_script(script, cfg)]
    return script


def stage_tts(script, cfg, work: Path, report: dict):
    adir = work / "audio"
    synthesize(script, cfg, adir)
    for rnd in range(2):
        findings = qa.check_audio_scenes(script, cfg)
        redo = {i for f in findings if not f.ok and f.action == "retts" for i in f.targets}
        if not redo:
            break
        log.info("re-synthesising scenes %s", sorted(redo))
        for s in script["scenes"]:
            if s["id"] in redo and s.get("audio"):
                Path(s["audio"]["wav"]).unlink(missing_ok=True)
                Path(s["audio"]["wav"]).with_suffix(".json").unlink(missing_ok=True)
        synthesize(script, cfg, adir, only_ids=redo)
    report["audio_findings"] = [f.to_dict() for f in qa.check_audio_scenes(script, cfg)]
    _save(script, work)


def narration_seconds(script, cfg) -> float:
    return sum(s["audio"]["duration"] for s in script["scenes"]) + \
        cfg["video"]["scene_gap_seconds"] * len(script["scenes"])


def stage_length(llm, script, cfg, work: Path, report: dict):
    """Measure the real narration length and grow the story until it reaches the target."""
    target = cfg["video"]["target_minutes"] * 60
    for rnd in range(8):
        total = narration_seconds(script, cfg)
        words = scr.total_words(script)
        wps = words / max(1.0, sum(s["audio"]["duration"] for s in script["scenes"]))
        report.setdefault("length_rounds", []).append({"seconds": round(total), "words": words,
                                                        "measured_wps": round(wps, 2)})
        log.info("narration %.1f min (target %.1f), measured %.2f words/s", total / 60, target / 60, wps)
        if total >= 0.9 * target:
            break
        outro = [s for s in script["scenes"] if s.get("outro")]
        script["scenes"] = [s for s in script["scenes"] if not s.get("outro")]
        scr.expand(llm, script, cfg, int((target - total) * wps))
        script["scenes"].extend(outro)
        scr.normalise_scenes(script, cfg)
        drop_repeats(script, cfg, report)
        _save(script, work)
        synthesize(script, cfg, work / "audio")  # cached clips are reused
    _save(script, work)


def stage_images(script, cfg, work: Path, report: dict, force_ids: set[int] | None = None):
    idir = work / "images"
    todo = force_ids if force_ids is not None else {
        s["id"] for s in script["scenes"] if not (s.get("image") and Path(s["image"]["path"]).exists())}
    if todo:
        generate_images(script, cfg, idir, only_ids=todo)
        _save(script, work)
    if cfg["images"].get("vision_check", True):
        from .images import vision_check
        era = script.get("era_en", "19th century Bengal")
        for s in script["scenes"]:
            if s["image"]["provider"] != "placeholder" and "vision_checked" not in s["image"]:
                s["image"]["vision_problems"] = vision_check(s["image"]["path"], s["image_prompt_en"], era)
                s["image"]["vision_checked"] = True
    for rnd in range(2):
        findings = qa.check_images(script, cfg)
        redo = {i for f in findings if not f.ok and f.action == "regen_images" and f.severity == "fail"
                for i in f.targets}
        if not redo:
            break
        log.info("regenerating images %s (round %d)", sorted(redo), rnd + 1)
        for s in script["scenes"]:
            if s["id"] in redo:
                s["regen"] = s.get("regen", 0) + 1
        generate_images(script, cfg, idir, only_ids=redo)
        _save(script, work)
    report["image_findings"] = [f.to_dict() for f in qa.check_images(script, cfg)]


def stage_render(script, cfg, work: Path, report: dict) -> tuple[Path, dict, list]:
    final = work / "final.mp4"
    findings = []
    tl = None
    import hashlib

    for attempt in range(3):
        tl = build_timeline(script, cfg, work)
        key = hashlib.sha1(json.dumps([tl["scenes"], [c["text"] for c in tl["cues"]], cfg["video"]],
                                      sort_keys=True, default=str).encode()).hexdigest()
        keyfile, video = work / "render.key", work / "video_only.mp4"
        if video.exists() and keyfile.exists() and keyfile.read_text() == key:
            log.info("timeline unchanged – reusing rendered video")
        else:
            video = render_video(tl, cfg, work)
            keyfile.write_text(key)
        music = make_music(tl["total"], work, cfg, seed=hash(script["title_bn"]) % 1000)
        audio = build_audio(tl, cfg, work, music)
        mux(video, audio, final)
        findings = qa.check_video(final, tl, cfg)
        fails = _fails(findings)
        log.info("render attempt %d: failing %s", attempt + 1, [f.check for f in fails])
        report.setdefault("render_attempts", []).append([f.check for f in fails])
        if not fails:
            break
        regen = {i for f in fails if f.action == "regen_images" for i in f.targets}
        if regen:
            stage_images(script, cfg, work, report, force_ids=regen)
            continue
        remix = [f for f in fails if f.action == "remix"]
        if remix:  # move the music gain so the bed lands ~20 dB under the voice, then re-mix only
            measured = remix[0].targets[0]
            cfg["music"]["volume_db"] += measured - 20
            log.info("music bed %.1f dB under voice -> music gain now %.1f dB", measured, cfg["music"]["volume_db"])
            audio = build_audio(tl, cfg, work, music)
            mux(video, audio, final)
            findings = qa.check_video(final, tl, cfg)
            if not _fails(findings):
                break
            continue
        if any(f.action == "renorm" for f in fails):
            # one more normalisation pass on the final mix usually lands within ±1 LU
            audio = build_audio(tl, cfg, work, music)
            mux(video, audio, final)
            findings = qa.check_video(final, tl, cfg)
            if not _fails(findings):
                break
            continue
        break  # nothing automatic left to try
    return final, tl, findings


def build_metadata(script, tl, cfg) -> dict:
    def stamp(t):
        t = int(t)
        h, m, s = t // 3600, (t % 3600) // 60, t % 60
        return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

    chapters = "\n".join(f"{stamp(c['start'])} {c['title_bn']}" for c in tl["chapters"])
    hashtags = " ".join(h if h.startswith("#") else f"#{h}" for h in script.get("hashtags", [])[:3])
    disclosure = ("এই ভিডিওর ছবি ও কণ্ঠস্বর কৃত্রিম বুদ্ধিমত্তার সাহায্যে তৈরি। গল্পটি ঐতিহাসিক প্রেক্ষাপটে "
                  "নির্মিত একটি নাট্যরূপ; চরিত্র ও ঘটনার বিবরণ শিল্পের প্রয়োজনে কল্পিত হতে পারে।")
    desc = "\n\n".join(x for x in [
        script.get("description_bn", "").strip(),
        "অধ্যায়সমূহ:\n" + chapters if len(tl["chapters"]) >= 3 else "",
        disclosure,
        hashtags,
    ] if x)
    desc = desc.replace("<", "").replace(">", "")[:4900]
    tags, total = [], 0
    for t in script.get("tags", []):
        t = t.replace("<", "").replace(">", "").replace(",", " ").strip().lstrip("#")
        if t and total + len(t) + 3 <= 480:
            tags.append(t)
            total += len(t) + 3
    title = script["title_bn"].replace("<", "").replace(">", "").strip()[:100]
    return {"title": title, "description": desc, "tags": tags}


def contact_sheet(video: Path, out: Path, duration: float):
    step = max(5.0, duration / 20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf",
                    f"fps=1/{step:.2f},scale=480:-1,tile=4x5:padding=4", "-frames:v", "1", str(out)], check=True)


def write_report(work: Path, report: dict):
    (work / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# QA report – {report.get('title', '')}", "",
             f"* Topic: {report.get('topic')}", f"* Duration: {report.get('duration_min', 0):.2f} min",
             f"* Result: **{'PASS' if report.get('passed') else 'FAIL'}**",
             f"* Script editor rounds: {report.get('script_rounds')}", "",
             "| area | check | result | detail |", "|---|---|---|---|"]
    for c in report.get("checks", []):
        res = "✅" if c["ok"] else ("⚠️" if c["severity"] == "warn" else "❌")
        detail = str(c["detail"]).replace("|", "/")[:160]
        lines.append(f"| {c['area']} | {c['check']} | {res} | {detail} |")
    (work / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
def run(cfg, topic: str | None = None, workdir: str | None = None, do_upload: bool = False,
        revoice: bool = False) -> dict:
    llm = LLM(cfg)
    if workdir:
        work = Path(workdir)
    else:
        work = ROOT / "output" / f"{dt.date.today().isoformat()}_{_slug(topic or 'daily')}"
    work.mkdir(parents=True, exist_ok=True)
    report: dict = {"started": dt.datetime.now().isoformat(timespec="seconds"), "workdir": str(work)}

    script = stage_script(llm, cfg, work, topic, report)
    report.update(topic=script["topic"], title=script["title_bn"])
    if revoice:  # new narration for an existing video: keep script and images, redo voice + render
        script.pop("tts_engine", None)
        for s in script["scenes"]:
            s.pop("audio", None)
    stage_tts(script, cfg, work, report)
    if not revoice:
        stage_length(llm, script, cfg, work, report)
    stage_images(script, cfg, work, report)
    final, tl, video_findings = stage_render(script, cfg, work, report)
    thumb = make_thumbnail(script, cfg, work)
    srt = write_srt(tl, script, work / "captions.bn.srt")
    meta = build_metadata(script, tl, cfg)
    (work / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    contact_sheet(final, work / "contact_sheet.jpg", tl["total"])

    findings = (qa.check_script(script, cfg) + qa.check_audio_scenes(script, cfg) + qa.check_images(script, cfg)
                + video_findings + qa.check_thumbnail(thumb) + qa.check_metadata(meta))
    summary = qa.summarize(findings)
    report.update(summary, duration_min=tl["total"] / 60, llm_calls=llm.calls,
                  outputs={"video": str(final), "thumbnail": str(thumb), "captions": str(srt)})
    write_report(work, report)
    log.info("QA %s: %d failing, %d warnings", "PASS" if summary["passed"] else "FAIL",
             summary["fail_count"], summary["warn_count"])

    from . import upload as up
    video_id = None
    if do_upload and cfg["youtube"].get("upload", True):
        if not summary["passed"]:
            log.error("QA failed – NOT uploading. See %s", work / "report.md")
        elif not up.credentials_available():
            log.warning("YouTube credentials not set – skipping upload")
        else:
            video_id = up.upload(final, thumb, meta, cfg, srt)
    report["video_id"] = video_id
    write_report(work, report)
    status = "uploaded" if video_id else ("rendered" if summary["passed"] else "failed_qa")
    topics.record(script["topic"], script["title_bn"], video_id, status)
    return report
