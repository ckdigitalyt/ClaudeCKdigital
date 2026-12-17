"""Script generation: outline -> chapters -> scenes, then a critic/revise loop.

The output (script.json) is the single source of truth for the rest of the pipeline:
    {topic, title_bn, thumbnail{...}, characters[...], chapters[{title_bn}],
     scenes[{id, chapter, narration_bn, image_prompt_en, camera}], description_bn, tags, ...}
"""
from __future__ import annotations

import json
import logging
import math

from . import textutil as tu

log = logging.getLogger("bvg.script")

SYSTEM = (
    "You are the head writer of a hugely popular Bengali YouTube channel that tells immersive, "
    "cinematic, story-driven narratives about life in old Bengal (সেকালের বাংলা). You write natural, "
    "flowing, emotional standard Bengali (চলিত ভাষা) narration meant to be read aloud by a single "
    "narrator, in the style of a gripping audio story: vivid sensory detail, suspense, small human "
    "moments, rhetorical questions to the viewer, and historically plausible context. You never invent "
    "precise statistics, exact quotations or specific dates you are not sure of; when unsure, you say "
    "'সেকালে' or 'শোনা যায়'. You always answer with valid JSON only."
)

CAMERAS = ["zoom_in", "zoom_out", "pan_left", "pan_right", "pan_up", "pan_down"]


# ---------------------------------------------------------------------------
# validation helpers (raise AssertionError -> LLM retry)
# ---------------------------------------------------------------------------
def _check_core(o, n_chapters):
    assert o.get("title_bn") and tu.bengali_ratio(o["title_bn"]) > 0.7, "title_bn must be Bengali"
    assert isinstance(o.get("chapters"), list) and len(o["chapters"]) >= max(3, n_chapters - 2)
    for c in o["chapters"]:
        assert c.get("title_bn") and c.get("summary_en"), "chapter needs title_bn + summary_en"
    assert isinstance(o.get("characters"), list)


def _check_packaging(o):
    th = o.get("thumbnail") or {}
    assert th.get("line1") and th.get("line2"), "thumbnail lines missing"
    assert o.get("description_bn") and isinstance(o.get("tags"), list)


def _check_scenes(obj, min_scenes):
    sc = obj.get("scenes")
    assert isinstance(sc, list) and len(sc) >= min_scenes, f"need >= {min_scenes} scenes"
    for s in sc:
        assert s.get("narration_bn") and s.get("image_prompt_en"), "scene fields missing"
        assert tu.bengali_ratio(s["narration_bn"]) > 0.9, "narration must be Bengali script"


# ---------------------------------------------------------------------------
def build_outline(llm, topic: str, cfg) -> dict:
    """Two small calls (free endpoints truncate long answers): story core, then packaging."""
    sc = cfg["script"]
    target_words = cfg["video"]["target_minutes"] * 60 * sc["words_per_second"]
    n_chapters = max(4, min(8, round(target_words / 220)))
    prompt = f"""
Plan a ~{cfg['video']['target_minutes']}-minute Bengali narrated story video.
TOPIC: {topic}

Structure: chapter 1 is a gripping cold-open hook that throws the viewer into a dramatic moment;
middle chapters follow the journey/story chronologically with rising tension and vivid period
detail (food, clothing, money, transport, customs, dangers); the final chapter resolves the story
and reflects on how that world has vanished. Use exactly {n_chapters} chapters.

Return compact JSON with keys:
- "title_bn": YouTube title in Bengali, max 80 characters, curiosity-driven, in the pattern
  "<journey or subject>: <danger or hook> | সেকালের বাংলার <promise>"
- "era_en": e.g. "Bengal, 1850s"; "setting_en": one short English sentence
- "characters": 2-3 recurring characters, each {{"name_bn", "name_en", "visual_en"}}; visual_en is a short
  fixed English description of max 10 words (role + clothing colours, e.g. "middle-aged farmer, white dhoti, ochre shawl")
- "chapters": list of {{"title_bn": 2-5 word Bengali title, "summary_en": max 2 short sentences}}
"""
    o = llm.complete(prompt, SYSTEM, json_mode=True, temperature=0.9,
                     validate=lambda x: _check_core(x, n_chapters))
    o["topic"] = topic
    beats_prompt = f"""
Story plan for "{o['title_bn']}" ({o.get('era_en')}):
{json.dumps([c['summary_en'] for c in o['chapters']], ensure_ascii=False)}
For EACH of the {len(o['chapters'])} chapters, list 4-5 concrete, vivid story beats (max 10 English words each)
with period detail and rising tension. Return JSON: {{"beats": [["beat", ...], ...]}} (one list per chapter).
"""

    def ok_beats(x):
        assert isinstance(x.get("beats"), list) and len(x["beats"]) >= len(o["chapters"]) - 1

    beats = llm.complete(beats_prompt, SYSTEM, json_mode=True, temperature=0.8, validate=ok_beats)["beats"]
    for c, b in zip(o["chapters"], beats):
        c["beats_en"] = b if isinstance(b, list) else [str(b)]
    pk_prompt = f"""
Video title: {o['title_bn']}
Story: {json.dumps([c['summary_en'] for c in o['chapters']], ensure_ascii=False)}
Characters: {json.dumps([c.get('visual_en') for c in o.get('characters', [])], ensure_ascii=False)}

Create YouTube packaging as compact JSON:
- "thumbnail": {{"line1": 2-4 Bengali words, "line2": 2-4 Bengali words (may end with !),
   "highlight": one word from line1/line2 to colour red, "ribbon": 3-6 Bengali words naming the danger/hook,
   "corner": 3-5 Bengali words like "সেকালের অজানা কাহিনি"}}
- "thumbnail_prompt_en": English image prompt (max 50 words): dramatic crowded colourful scene, main
  characters' worried faces in the foreground, the danger behind them
- "description_bn": two short Bengali paragraphs (max 90 words total), no hashtags, no links
- "tags": 12 short search tags (Bengali and English mix)
- "hashtags": 3 hashtags like "#সেকালেরবাংলা"
"""
    pk = llm.complete(pk_prompt, SYSTEM, json_mode=True, temperature=0.8, validate=_check_packaging)
    o.update({k: pk[k] for k in ("thumbnail", "thumbnail_prompt_en", "description_bn", "tags", "hashtags")
              if k in pk})
    return o


def _character_sheet(outline) -> str:
    return "\n".join(
        f"- {c.get('name_bn')} / {c.get('name_en')}: {c.get('visual_en')}" for c in outline.get("characters", [])
    )


SCENES_PER_CALL = 4  # keyless endpoints truncate at ~1500 tokens; Bengali is token-heavy
SCENES_PER_CALL_LONG = 12  # Gemini/Groq: a whole chapter per call = better continuity


def write_chapter(llm, outline, idx: int, cfg, previous_tail: str) -> list[dict]:
    sc = cfg["script"]
    chapters = outline["chapters"]
    target_words = cfg["video"]["target_minutes"] * 60 * sc["words_per_second"]
    words_per_chapter = target_words / len(chapters)
    avg_scene = (sc["scene_words_min"] + sc["scene_words_max"]) / 2
    n_scenes = max(3, round(words_per_chapter / avg_scene))
    ch = chapters[idx]
    beats = ch.get("beats_en") or [ch["summary_en"]]
    is_first, is_last = idx == 0, idx == len(chapters) - 1
    per_call = SCENES_PER_CALL_LONG if llm.long_output else SCENES_PER_CALL
    n_parts = math.ceil(n_scenes / per_call)
    scenes: list[dict] = []
    tail = previous_tail
    for part in range(n_parts):
        k = min(per_call, n_scenes - part * per_call)
        b0 = round(part * len(beats) / n_parts)
        b1 = max(b0 + 1, round((part + 1) * len(beats) / n_parts))
        part_beats = beats[b0:b1]
        extra = ""
        if is_first and part == 0:
            extra = ("This is the COLD OPEN of the video: start in the middle of a tense moment and address "
                     "the viewer directly (e.g. 'ভাবুন তো...'), then hint at the journey ahead.")
        if is_last and part == n_parts - 1:
            extra = ("These are the LAST scenes of the video: resolve the story emotionally and reflect on how "
                     "that world has vanished. Do NOT ask viewers to subscribe (added separately).")
        prompt = f"""
VIDEO: {outline['title_bn']} | ERA: {outline.get('era_en')} | SETTING: {outline.get('setting_en')}
CHARACTERS (keep names/looks consistent):
{_character_sheet(outline)}
CHAPTER {idx + 1}/{len(chapters)} "{ch['title_bn']}": {ch['summary_en']}
Cover these beats now: {json.dumps(part_beats, ensure_ascii=False)}
Story so far (most recent part) – do NOT repeat anything already told, move the story forward:
"{tail[-1400:]}"
{extra}

Write exactly {k} consecutive scenes continuing the story.
narration_bn: {sc['scene_words_min']}-{sc['scene_words_max']} Bengali words (1-3 sentences), pure Bengali
script (no English words/Latin letters, numbers in Bengali), spoken storytelling style with sensory
detail, every sentence ends with । ! or ?, no quotation marks, no labels. Do NOT describe the
characters' looks in the narration (looks belong only in image prompts); never repeat a moment
or image that was already narrated.
image_prompt_en: one English sentence (max 35 words) that STARTS with the place and the action
(e.g. "Night ambush on a forest road: bandits with torches leap from a bamboo grove..."), then time of day
and weather. Mention characters only briefly by role + 3-5 clothing words (e.g. "a farmer in white dhoti"),
never a portrait description. Prefer wide or medium story shots; close-ups rarely. Period-accurate and
culturally specific (e.g. "Bengali wooden country boat with a thatched bamboo cabin", "mud-walled thatched
hut", "brick ghat steps"). No text in image.
Return JSON: {{"scenes": [{{"narration_bn": "...", "image_prompt_en": "...", "camera": one of {CAMERAS}}}]}}
"""
        obj = llm.complete(prompt, SYSTEM, json_mode=True, temperature=0.85,
                           validate=lambda x, k=k: _check_scenes(x, max(1, k - 1)))
        new = obj["scenes"][:k + 1]
        scenes.extend(new)
        tail = (tail + " " + " ".join(s["narration_bn"] for s in new))[-1400:]
    return scenes


# ---------------------------------------------------------------------------
# deterministic normalisation
# ---------------------------------------------------------------------------
def normalise_scenes(script: dict, cfg) -> dict:
    """Clean text, split over-long scenes, merge tiny ones, assign ids and cameras."""
    sc = cfg["script"]
    out = []
    for s in script["scenes"]:
        text = tu.clean_narration(s["narration_bn"])
        if not text:
            continue
        s = {**s, "narration_bn": text}
        # split scenes that are far too long at sentence boundaries
        if tu.word_count(text) > sc["scene_words_max"] * 1.4:
            sents = tu.sentences(text)
            if len(sents) > 1:
                half, acc, first = tu.word_count(text) / 2, 0, []
                for i, st in enumerate(sents):
                    acc += tu.word_count(st)
                    first.append(st)
                    if acc >= half and i < len(sents) - 1:
                        break
                rest = sents[len(first):]
                if rest:
                    out.append({**s, "narration_bn": " ".join(first)})
                    out.append({**s, "narration_bn": " ".join(rest),
                                "image_prompt_en": "close-up detail shot: " + s["image_prompt_en"],
                                "_split": True})
                    continue
        out.append(s)
    merged = []
    for s in out:
        if merged and tu.word_count(s["narration_bn"]) < 6 and merged[-1]["chapter"] == s["chapter"]:
            merged[-1]["narration_bn"] += " " + s["narration_bn"]
        else:
            merged.append(s)
    for i, s in enumerate(merged):
        s["id"] = i
        cam = s.get("camera")
        if cam not in CAMERAS:
            cam = CAMERAS[i % len(CAMERAS)]
        if i and merged[i - 1]["camera"] == cam:  # never repeat the same move twice in a row
            cam = CAMERAS[(CAMERAS.index(cam) + 1) % len(CAMERAS)]
        s["camera"] = cam
    script["scenes"] = merged
    return script


def add_outro(script: dict, cfg) -> None:
    last = script["scenes"][-1]
    script["scenes"].append({
        "chapter": last["chapter"],
        "narration_bn": tu.clean_narration(cfg["channel"]["subscribe_line"]),
        "image_prompt_en": ("wide cinematic establishing shot of a calm Bengal river at golden sunset, "
                            "country boats with sails silhouetted, fishermen, palm trees, peaceful"),
        "camera": "zoom_out",
        "outro": True,
    })


# ---------------------------------------------------------------------------
# critic / reviser
# ---------------------------------------------------------------------------
def numbered_script(script) -> str:
    lines = []
    for s in script["scenes"]:
        ch = script["chapters"][s["chapter"]]["title_bn"]
        lines.append(f"[{s['id']}] ({ch}) {s['narration_bn']}")
    return "\n".join(lines)


def critique(llm, script) -> dict:
    prompt = f"""
You are a strict senior editor reviewing a Bengali narration script for a YouTube story video titled
"{script['title_bn']}" (topic: {script['topic']}). Scenes are numbered.

{numbered_script(script)}

Score 0-10 for: "hook" (do the first 3 scenes grab attention?), "storytelling" (tension, emotion,
continuity, satisfying end), "language" (natural, fluent, grammatical Bengali; no awkward machine
translation; no English words), "accuracy" (historically plausible, no anachronisms or dubious
precise facts), "pacing" (no repetition, no filler). "overall" is your honest overall score.
List concrete problems: each {{"scene": id, "problem": "...", "instruction": "how to rewrite"}}.
Only list scenes that genuinely need rewriting (max 8). Keep every text field under 25 words. Return JSON:
{{"scores": {{...}}, "overall": number, "issues": [...], "summary": "one sentence"}}
"""

    def ok(o):
        assert isinstance(o.get("overall"), (int, float)) and isinstance(o.get("issues"), list)

    return llm.complete(prompt, SYSTEM, json_mode=True, temperature=0.2, validate=ok)


def _as_id(v):
    try:
        return int(str(v).strip().lstrip("[").rstrip("]"))
    except (TypeError, ValueError):
        return None


def revise(llm, script, issues: list[dict]) -> int:
    """Rewrite flagged scenes. An empty narration_bn deletes a scene (used to merge repetitive runs)."""
    by_id = {s["id"]: s for s in script["scenes"]}
    targets = []
    for i in issues:
        sid = _as_id(i.get("scene"))
        if sid in by_id and not by_id[sid].get("outro"):
            targets.append({**i, "scene": sid})
    if not targets:
        return 0
    if len(targets) > SCENES_PER_CALL:  # keep each answer short enough for free endpoints
        return sum(revise(llm, script, targets[i:i + SCENES_PER_CALL])
                   for i in range(0, len(targets), SCENES_PER_CALL))
    context = numbered_script(script)
    asks = "\n".join(f"- scene {i['scene']}: {i.get('problem')} -> {i.get('instruction')}" for i in targets)
    prompt = f"""
Full script for context:
{context}

Rewrite ONLY the scenes listed below according to the editor's notes. Keep continuity with
neighbouring scenes, similar length, pure Bengali script, spoken storytelling style, sentences ending
in । ! or ?. If a note says scenes are repetitive and should be merged, rewrite the listed scene to
carry the merged content and return an empty narration_bn for any listed scene that becomes redundant.
{asks}

Return JSON: {{"scenes": [{{"id": number, "narration_bn": "..."}}]}}
"""
    wanted = {t["scene"] for t in targets}

    def ok(o):
        assert isinstance(o.get("scenes"), list) and o["scenes"], "no scenes list"
        good = [x for x in o["scenes"] if _as_id(x.get("id")) in wanted and
                (x.get("narration_bn", "") == "" or tu.bengali_ratio(x["narration_bn"]) > 0.9)]
        assert good, "no valid rewritten scene"

    obj = llm.complete(prompt, SYSTEM, json_mode=True, temperature=0.7, validate=ok)
    n = 0
    for x in obj["scenes"]:
        sid = _as_id(x.get("id"))
        if sid not in wanted:
            continue
        text = x.get("narration_bn", "")
        if text and tu.bengali_ratio(text) <= 0.9:
            continue
        by_id[sid]["narration_bn"] = tu.clean_narration(text) if text else ""
        by_id[sid]["revised"] = by_id[sid].get("revised", 0) + 1
        n += 1
    script["scenes"] = [x for x in script["scenes"] if x["narration_bn"]]
    return n


def expand(llm, script, cfg, missing_words: int) -> None:
    """Add scenes to the shortest middle chapter when the script is too short."""
    counts = {}
    for s in script["scenes"]:
        counts[s["chapter"]] = counts.get(s["chapter"], 0) + tu.word_count(s["narration_bn"])
    middle = [c for c in counts if 0 < c < len(script["chapters"]) - 1] or list(counts)
    ch = min(middle, key=lambda c: counts[c])
    ch_scenes = [s for s in script["scenes"] if s["chapter"] == ch]
    n_new = min(SCENES_PER_CALL, max(2, math.ceil(missing_words / 24)))
    prompt = f"""
Script so far:
{numbered_script(script)}

The video is too short. Write {n_new} NEW scenes to insert at the end of chapter
"{script['chapters'][ch]['title_bn']}" (after scene {ch_scenes[-1]['id']}), deepening it with vivid
period detail and character moments, flowing naturally into the next scene.
Characters: {_character_sheet(script)}
Same rules: pure Bengali narration 14-34 words per scene; English image_prompt_en with full character
descriptions. Return JSON: {{"scenes": [{{"narration_bn": "...", "image_prompt_en": "...", "camera": "..."}}]}}
"""
    obj = llm.complete(prompt, SYSTEM, json_mode=True, temperature=0.85,
                       validate=lambda x: _check_scenes(x, 1))
    pos = script["scenes"].index(ch_scenes[-1]) + 1
    for k, s in enumerate(obj["scenes"]):
        s["chapter"] = ch
        script["scenes"].insert(pos + k, s)


# ---------------------------------------------------------------------------
def generate_script(llm, topic: str, cfg) -> dict:
    outline = build_outline(llm, topic, cfg)
    log.info("outline: %s (%d chapters)", outline["title_bn"], len(outline["chapters"]))
    scenes, tail = [], ""
    for i in range(len(outline["chapters"])):
        chs = write_chapter(llm, outline, i, cfg, tail)
        for s in chs:
            s["chapter"] = i
        scenes.extend(chs)
        tail = (tail + " " + " ".join(s["narration_bn"] for s in chs))[-1400:]
        log.info("chapter %d: %d scenes", i + 1, len(chs))
    script = {**outline, "scenes": scenes}
    normalise_scenes(script, cfg)
    return script


def total_words(script) -> int:
    return sum(tu.word_count(s["narration_bn"]) for s in script["scenes"])


PROMPTS_PER_CALL = 8


def refine_image_prompts(llm, script) -> int:
    """Rewrite every image prompt into the scene-led format that free image models follow well
    (portrait-led prompts turn into posed catalogue pictures). Short English output, so batches
    fit keyless endpoints."""
    chars = _character_sheet(script)
    scenes = [s for s in script["scenes"] if not s.get("prompt_refined")]
    done = 0
    for i in range(0, len(scenes), PROMPTS_PER_CALL):
        batch = scenes[i:i + PROMPTS_PER_CALL]
        items = "\n".join(f'{s["id"]}: narration="{s["narration_bn"]}" | old prompt="{s["image_prompt_en"]}"'
                          for s in batch)
        prompt = f"""
Era: {script.get('era_en')}. Characters: {chars}
Rewrite each image prompt for a free text-to-image model, max 35 English words each:
START with the place and the action/moment from the narration, then time of day/weather; mention
characters only by role + 3-5 clothing words (no faces, ages or body descriptions); prefer wide or medium
story shots; culturally specific 19th-century Bengal details; nothing modern; no text.
{items}
Return JSON: {{"prompts": [{{"id": number, "image_prompt_en": "..."}}]}}
"""

        def ok(o):
            assert isinstance(o.get("prompts"), list) and o["prompts"]

        try:
            obj = llm.complete(prompt, SYSTEM, json_mode=True, temperature=0.4, validate=ok)
        except Exception as e:  # noqa: BLE001 - keep the original prompts if the refiner fails
            log.warning("prompt refinement failed for batch %d: %s", i // PROMPTS_PER_CALL, e)
            continue
        by_id = {s["id"]: s for s in batch}
        for p in obj["prompts"]:
            sid = _as_id(p.get("id"))
            text = (p.get("image_prompt_en") or "").strip()
            if sid in by_id and 5 <= len(text.split()) <= 60:
                by_id[sid]["image_prompt_en"] = text
                by_id[sid]["prompt_refined"] = True
                by_id[sid].pop("image", None)  # force a new illustration for the new prompt
                done += 1
    return done
