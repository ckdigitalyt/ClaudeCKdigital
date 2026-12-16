"""Write a new episode file with an LLM (Gemini free key, then Groq, then keyless Pollinations).

    python tools/longform/write_episode.py "TOPIC" NAME

Used by daily.py when the hand-written queue is empty: it takes the next unused line of
tools/longform/topics.txt. The finished episode tools/longform/episodes/biye_1930.json is the example
it is shown, so new episodes keep the channel's structure: a cold open from the emotional peak, one
named protagonist, an open question paid off later, period detail, a reflective last line.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
LF = ROOT / "tools/longform"
MOODS = {"mystery", "dawn", "festive", "hush", "reveal", "farewell", "outro"}
SFX = {"conch", "ulu", "bell", "crowd", "fire", "drum_roll"}
MOVES = {"push", "pull", "pan_left", "pan_right", "punch"}

SYSTEM = """You write scripts for a Bengali YouTube channel of 2-minute illustrated stories about everyday life in
old Bengal (1900-1960). Each episode follows one fictional family through one day or one event, told by a warm
male narrator in natural spoken Kolkata Bengali (চলিত ভাষা, not সাধু). Viewers are Bengalis who love nostalgia.
What makes episodes work:
- Scene 0 is a cold open from the most emotional or surprising moment, posed as a question or promise that is only
  paid off near the end. Scene 1 says when and where and invites the viewer back in time.
- One named protagonist with a clear feeling (anxious, excited, homesick); show the day through their eyes.
- Concrete, sensory period detail (sounds, food, objects, prices, words people used). Only facts you are sure of
  for that period and place; never invent dates, famous names or statistics.
- Short spoken sentences; 225-250 words in total; 13-15 scenes; the peak moment gets a scene of 1-2 short
  sentences followed by a long pause.
- The last story scene is a single reflective line; the final scene asks viewers a question to answer in comments.
Output only JSON in exactly the format of the example."""

RULES = """Rules for the JSON:
- "characters": 2 or 3 people, NAME in capitals -> one sentence: name, age, face, hair, and exact clothing and
  colours (this text is the reference for every image, so be specific). If the protagonist changes clothes, add a
  second entry such as "RANU_DAY" and map it in "char_base" to the first.
- Every scene: "id", "narration_bn", "gap" (seconds of silence after: 0.7 normal, 1.0-1.5 emotional, 2.0-2.5 after
  the peak, 3.6 after scene 1 where the title card plays, with "card": true), "mood" (one of mystery, dawn,
  festive, hush, reveal, farewell, outro; may add "mood2" and "mood2_at"), optional "sfx" (kinds: conch, ulu,
  bell, crowd, fire, drum_roll, with "at" seconds and "gain" 0.08-0.3), optional "place" (a short lower-third
  like "উত্তর কলকাতা · ১৯৩০" on the first real scene) and "chapter" (5-6 chapters, the first on scene 0, each
  chapter at least 3 scenes long).
- "shots": 2-3 per scene, 28-32 in total, ids "s01", "s02", ... in order. "p" is an English image prompt for that
  moment: setting, action, light; name each character in it and restate what they wear. "chars" lists the
  characters in it (max 3). "move" one of push, pull, pan_left, pan_right, punch; "focus" [x, y] on faces; "fade":
  true on the first shot of a new time of day; "w" relative length.
- "style": copy the example's style string exactly. "img_dir": "tools/longform/NAME".
- "youtube": "title" = the title of packaging variant A (below).
  "description" in this order: 2 keyword-rich lines that restate the hook and name the place, year and topic; a
  bullet list "এই ভিডিওতে যা দেখবেন:" naming the customs, foods or objects shown (the words people search for);
  the placeholder CHAPTERS on its own line; the comment question; the placeholder SUBSCRIBE on its own line; one
  English paragraph with romanised Bengali search terms; the AI disclosure line like the example; 5-6 hashtags
  ending with #গল্পজানলা. "tags": 18-24 tags, under 450 characters in total: Bengali search phrases first, then
  romanised and English ones, ending with "golpo janla" and "গল্পজানলা".
- "packaging": exactly 3 variants (A, B, C) of title + thumbnail, each built on a DIFFERENT emotional moment of
  the story: A = the central mystery or stakes (what the viewer must stay to find out), B = the peak moment itself,
  C = the emotional payoff or a surprising custom. Each variant:
  {"title": ..., "lines": [[1-2 words, "yellow"], [1-3 words, "white"]], "art": {"p": English prompt, "chars": [...]},
   "mark": "?" or omitted}.
  Title rules: 35-60 characters before "| "; the hook in the first 3-4 words; concrete stakes about a person
  ("যাকে কোনওদিন দেখেনি, তার সঙ্গেই সারাজীবন!") or a question the video answers ("... কেন?"); then "| " and the
  searchable topic with the period ("১০০ বছর আগের বাঙালি বিয়ে"). Never promise anything the story does not show.
  Thumbnail text rules: 2-5 Bengali words in total, never repeating the title's words; it adds the missing half
  (title = stakes, thumbnail = the moment, or the reverse); keep each line short so the letters are huge.
  Art prompt rules: one dominant subject in extreme close-up with a strong readable emotion (fear, awe, tears,
  shock), placed in the right 55% of the frame, the left 40% dark and plain for text; dramatic warm light, deep
  shadows, rich saturated colours; restate the characters' clothing; 1-3 characters, named in "chars".
- "badge": 1-3 words that fix the time and place, like "১৯৩০ · কলকাতা"."""


def validate(ep):
    assert isinstance(ep, dict) and ep.get("scenes") and ep.get("characters") and ep.get("youtube")
    words = sum(len(s["narration_bn"].split()) for s in ep["scenes"])
    assert 190 <= words <= 290, f"{words} words"
    assert 11 <= len(ep["scenes"]) <= 17
    ids = set()
    for s in ep["scenes"]:
        assert s.get("mood") in MOODS and s.get("shots"), s.get("id")
        assert re.search(r"[ঀ-৿]", s["narration_bn"])
        for f in s.get("sfx", []):
            assert f["kind"] in SFX
        for sh in s["shots"]:
            assert sh["id"] not in ids and sh.get("p")
            ids.add(sh["id"])
            assert all(c in ep["characters"] for c in sh.get("chars", [])), sh
            sh["move"] = sh.get("move") if sh.get("move") in MOVES else "push"
    assert 20 <= len(ids) <= 40, f"{len(ids)} shots"
    pk = ep["packaging"]
    assert len(pk) == 3, "3 packaging variants"
    for v in pk:
        head = v["title"].split("|")[0].strip()
        assert 20 <= len(head) <= 64 and len(v["title"]) <= 100, v["title"]
        assert 1 <= len(v["lines"]) <= 2 and sum(len(t.split()) for t, _ in v["lines"]) <= 5, v["lines"]
        assert v["art"]["p"] and all(c in ep["characters"] for c in v["art"].get("chars", [])), v
    ep["youtube"]["title"] = pk[0]["title"]


def write(topic: str, name: str) -> Path:
    from bvg.config import load_config
    from bvg.llm import LLM
    example = json.loads((LF / "episodes/biye_1930.json").read_text())
    tspec = json.loads((LF / "episodes/biye_1930_thumb.json").read_text())
    example["badge"] = tspec["badge"]
    example["packaging"] = [{k: v[k] for k in ("title", "lines", "art", "mark") if k in v} for v in tspec["variants"]]
    prompt = (f"Example episode (topic: a Bengali wedding around 1930):\n{json.dumps(example, ensure_ascii=False)}\n\n"
              f"{RULES.replace('NAME', name)}\n\nWrite a new episode on this topic: {topic}\nEpisode name: {name}")
    ep = LLM(load_config(None)).complete(prompt, SYSTEM, temperature=0.8, json_mode=True, max_tokens=16000,
                                         validate=validate)
    ep["style"], ep["img_dir"] = example["style"], f"tools/longform/{name}"
    ep.setdefault("seed", 3)
    pk, badge = ep.pop("packaging"), ep.pop("badge", "")
    ep["thumb_art"] = [{"id": f"t{i + 1}", "p": v["art"]["p"], "chars": v["art"].get("chars", [])}
                       for i, v in enumerate(pk)]
    (LF / "episodes" / f"{name}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1))
    variants = [{"art": f"tools/longform/{name}/t{i + 1}.jpg", "focus": [0.5, 0.4], "text_side": "left",
                 "lines": v["lines"], "title": v["title"], **({"mark": v["mark"]} if v.get("mark") else {})}
                for i, v in enumerate(pk)]
    (LF / "episodes" / f"{name}_thumb.json").write_text(json.dumps({"badge": badge, "variants": variants},
                                                                   ensure_ascii=False, indent=1))
    return LF / "episodes" / f"{name}.json"


if __name__ == "__main__":
    print(write(sys.argv[1], sys.argv[2]))
