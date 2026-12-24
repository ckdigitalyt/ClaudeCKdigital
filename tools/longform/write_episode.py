"""Write a new episode file with an LLM (Gemini free key, then Groq, then keyless Pollinations).

    python tools/longform/write_episode.py "TOPIC" NAME

Used by daily.py when the hand-written queue is empty: it takes the next unused line of
tools/longform/topics.txt. The finished episode tools/longform/episodes/biye_1930.json is the example
it is shown, so new episodes keep the channel's structure: a cold open from the emotional peak, one
named protagonist, an open question paid off later, period detail, a reflective last line.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
LF = ROOT / "tools/longform"
MOODS = {"mystery", "dawn", "festive", "hush", "reveal", "farewell", "outro"}
SFX = {"conch", "ulu", "bell", "crowd", "fire", "drum_roll", "owl", "jackal", "footsteps", "heartbeat", "knock",
       "thunder", "dog_howl"}
AMB = {"crickets", "wind", "rain", "water", "frogs"}
VOICES = {"NARRATOR", "MOTHER", "FATHER", "GRANDMOTHER", "ELDER_WOMAN", "GRANDFATHER", "TEEN_GIRL", "YOUNG_WOMAN", "YOUNG_MAN",
          "BOY", "GHOST"}
POP_POS = {"top_left", "top_right", "left", "right", "center"}
MOVES = {"push", "pull", "pan_left", "pan_right", "punch"}
SERIES = {"bhoot", "sekal"}

SYSTEM = """You write scripts for গল্পজানলা, a Bengali YouTube channel of 8-9 minute illustrated stories set in Bengal
between 1900 and 1999, told by a warm male narrator in natural spoken Kolkata Bengali (চলিত ভাষা, not সাধু).
Viewers are Bengalis aged 20-55 in West Bengal, Bangladesh and abroad who love stories of the old days.
Every episode belongs to one of two series (field "series"):
- "bhoot": a village ghost story from Bengal folklore (nishi, mechho bhoot, shankchunni, brahmadaitya, kanabhulo,
  boba-dhora, petni...). Ordinary, nostalgic life first (winter holidays at the mama-bari, a picnic, exam night,
  a wedding party), then one uncanny detail that grows. Scary through suggestion, never gore. Often a child or
  teenager is the protagonist and an elder (thakuma, dida) knows the old rule that saves them.
  A ghost never touches a child, never sits on or presses a child's body; it sits or stands nearby, and comes
  closer night by night (owner, 23 Dec 2026). When a scene's line is spoken by someone, that person is in its picture.
- "sekal": a human, emotional story of old Bengal: a person's one day, journey or turning point (a new bride, a
  postman, a widow's pilgrimage, a clerk's first salary, a family's journey home for the pujas), full of real
  customs and objects, with a twist of feeling at the end (a secret revealed, a kindness returned, a reunion).
What makes episodes work (learned from the channels that grow fastest in this niche):
- Scene 0 is a cold open of 15-25 seconds from the most shocking or moving moment, ending on an open question that
  is only answered near the end. Scene 1 (under the title card) is ONE short line that pulls the viewer in, in a
  different shape every episode: a question to the viewer ("ঘুম ভেঙে দেখেছেন, শরীরটা আর নড়ছে না?"), a then-and-now
  contrast ("আজ প্রথম মাইনে আসে ফোনের মেসেজে…"), a rumour still told ("হাওড়ার এক গ্রামে আজও লোকে এ গল্প বলে…"), a
  rule that was broken, a secret the family keeps. Never the formula "এ গল্প … বছর আগের … চলুন, ফিরে যাই সেই রাতে".
  Scene 2 starts inside the world with an image, a sound or a person, never with the date: the year and place
  are already on screen in the "place" lower-third, so do not open with "উনিশশো …, … মাস।". Weave the season in
  through details (খেজুর রসের হাঁড়ি, কুয়াশা, কালবৈশাখী) rather than naming the month in every story.
- The first minute decides everything (22 Dec 2026: on our videos 35% of viewers from Suggested left by 0:25 and
  55-65% by 0:50, during calm setup after the cold open). After the cold open, never step back into neutral
  description of the household, the wedding or the village. Every scene before 1:00 carries tension: a warning,
  a rule, a strange sign, a sound, someone who behaves oddly. The first eerie or surprising event of the main story
  (not only the cold open) happens before 0:50; who-is-who and backstory come later, through the events. Spend
  the scenes before 1:00 on short lines (6-12 words), and give 2-3 of them on-screen "texts" (2-4 words in
  Bengali naming the impossible detail or the danger, e.g. "ছায়া নেই!", "তিনটে টোকা"), as the viewer hears them.
- A concrete, countable hook works best: "গেলাম চারজন, ফিরলাম পাঁচজন", "মানুষ ডাকে তিনবার, নিশি দু'বার",
  "বাইশ জনকে খাইয়ে নিজে খেত পোড়া ভাত". Give the story one such image and return to it.
- One named protagonist with a clear want or fear; show everything through their eyes.
- Structure for 8-9 minutes: cold open; setup (who, where, what they want); first turn at about 1:30 that raises
  the stakes; a middle with a second complication or a story inside the story (an elder's tale, a letter, a
  memory); a false calm; the peak at about 6:30; the payoff of the cold open's question; one reflective line;
  the comment question. Something new must happen or be revealed every 40-60 seconds.
- Concrete, sensory period detail (sounds, food, objects, prices, words people used). Only facts you are sure of
  for that period and place; never invent dates, famous names or statistics.
- Short spoken sentences; the peak moment gets a scene of 1-2 short sentences followed by a long pause.
Output only JSON in exactly the format of the example."""

RULES = """Rules for the JSON:
- "characters": 2 or 3 people, NAME in capitals -> one sentence: name, age as a number ("a ten-year-old boy"),
  face, hair, then ", wearing" and the exact clothing and colours of that year and place (this text is the
  reference for every image, so be specific). A widow: plain borderless white sari, no bangles, no sindoor; a
  married woman: sindoor, white shankha and red pola bangles; a child is drawn small, as a child.
- "setting": one line naming the place, district, state and year for every picture, e.g. "a village in Howrah
  district, West Bengal, India, winter 1965"; the prompts must also only show things of that year and place
  (this line goes into every picture prompt; an episode that moves between eras or places also gives
  "paint_setting": one place only, e.g. "Bengal, India; each picture shows only the period its scene describes",
  or the model paints a collage of every era)
  (mud-and-thatch or old brick houses, hurricane lanterns, dhoti and chador; no wristwatches, electric poles,
  plastic or modern clothes unless the story has them). If the protagonist changes clothes, add a
  second entry such as "RANU_DAY" and map it in "char_base" to the first.
- "series": "bhoot" or "sekal" (see above).
- Night skies in image prompts: if a moon is shown, write "a full moon" (or "no moon, starless sky"); never a
  crescent moon, which reads as a religious symbol.
- Length: 900-1050 words of narration in total (about 8.5 minutes with pauses), 44-60 scenes.
- Every scene: "id", "narration_bn", "gap" (seconds of silence after: 0.7 normal, 1.0-1.5 emotional, 2.0-2.5 after
  the peak, 3.6 after scene 1 where the title card plays, with "card": true), "mood" (one of mystery, dawn,
  festive, hush, reveal, farewell, outro; may add "mood2" and "mood2_at"), optional "sfx" (kinds: conch, ulu,
  bell, crowd, fire, drum_roll, owl, jackal, footsteps, heartbeat, knock, thunder, dog_howl, with "at" seconds and
  "gain" 0.08-0.3; use them where the story names the sound: knocks on the door, an owl, jackals, steps behind),
  "amb" (the place's sound bed under the whole scene, one or two of crickets, wind, rain, water, frogs; give
  every outdoor or night scene one, e.g. a night by the pond = ["crickets", "frogs"], river = "water"; optional
  "amb_gain" 0.12-0.3, default 0.2, so the bed is clearly heard, about as loud as the music; leave it out in
  quiet indoor scenes and festive scenes). Sound design, thought through: a night outdoors is never silent: the
  bed runs unbroken through every scene in that place, and every 30-45 seconds of a night stretch gets one
  distant spot sound tied to the story (an owl in a pause, jackals far off when fear rises, a dog howling in the
  next village, footsteps on stubble behind them, a knock); just before a reveal drop the music for the scene
  ("mood_gain": 0.3) so only the crickets and the voice remain, then let the reveal hit, optional "place" (a short lower-third
  like "উত্তর কলকাতা · ১৯৩০" on the first real scene) and "chapter" (5-6 chapters, the first on scene 0, each
  chapter at least 4 scenes long; 7-9 chapters), and optional "texts": on-screen words that pop up exactly when
  the narrator says them, as the fastest-growing channels do: [{"text": 1-4 Bengali words, "say": the exact words of
  "narration_bn" at which it appears (it pops up the moment the narrator says them), "at": a fallback in seconds
  after the scene starts (number of words spoken before it / 2.1), "pos": top_left, top_right, left, right or center,
  on the side AWAY from the main face in that picture, "dur": 2-3.5}]. Use 8-14 in an episode, at most one per
  scene, only for what the viewer must not miss: the time ("রাত ২টো"), a count or the impossibility ("চারবার!",
  "পা ছ'জোড়া!"), the old rule ("পেছন ফিরে তাকাস না!"), a key name or object ("লাল ফিতে"). Never in the cold
  open's first 3 seconds, never on the card scene, never in the last scene.
- Voices: every character who speaks has their own voice. Top-level "voice_cast" maps each speaking character
  key to one of NARRATOR, MOTHER, FATHER, GRANDMOTHER, ELDER_WOMAN, GRANDFATHER, TEEN_GIRL, YOUNG_WOMAN, YOUNG_MAN, BOY, GHOST
  (the cast is fixed, so the same kind of character always sounds the same across episodes: TEEN_GIRL for any girl
  of about 8-17, like মিনু or পুতুল; BOY for any boy under 13, like বুলু or তাপু; ELDER_WOMAN for a woman of about 55-69
  and for every ঠাকুমা or দিদা (owner, 23 Dec 2026: a grandmother is about sixty-five, describe her so in prompts, never older),
  GRANDMOTHER only for a very old woman of 80 or more (an ancient গিন্নিমা); a spirit or ghost that speaks: GHOST, its voice is made eerie). In each scene where
  someone speaks, "lines": [{"who": character key, "say": the exact words they speak, copied character for
  character from "narration_bn"}, optional "tone": one of scared, crying, whispers, sad, angry, shouting,
  laughing, excited, nervous, tired, softly — how the line is acted], in order. Only direct speech: the narrator keeps "বললেন," and reported speech.
  Write dialogue so it reads as direct speech after a short lead-in ("দিদা বললেন, ফিরবি পাড়ার লোকের সঙ্গে।").
  Aim for 10-25 spoken lines in an episode: the voices are what make it feel like a radio play.
- "shots": 1-2 per scene, 60-78 in total, but only 32-38 NEW pictures (free image allowances are small): about
  half of the shots reuse an earlier picture with a clearly different framing. Spend new pictures where they
  matter: the cold open, every reveal and turning point, the climax and the ending each get a fresh picture;
  reuse only in quieter stretches (dialogue, reflection, returning to a place). Never show the same picture in
  two shots in a row unless the second is a real recut (zoom change of 0.25 or more, or a jump to another part of
  the picture), reuse any one picture at most 3 times, and make each reuse a real reframing (zoom 1.3 or
  more on a different face, hand or object, or a pan across a different part). Reuses are written as
  {"id": "s31", "reuse": "s12", "focus": [x, y], "zoom": 1.3, "move": ...} with no "p" (a close-up of a face,
  a hand or an object in that picture, or the wide view again when the story returns to that place), ids "s01", "s02", ... in order. "p" is an English image prompt for that
  moment: setting, action, light; name each character in it and restate what they wear. "chars" lists the
  characters in it (max 3; prefer 1-2: with 3 references the model mixes up faces and ages). Unnamed people:
  whenever two or more appear (villagers, old men, women at the ghat), describe EACH one differently in the
  prompt, left to right: age, build, face, hair or baldness, beard or moustache, spectacles, clothing colour, so
  no two look alike. Frame people with their whole heads in the picture and room above them; a close-up reuse
  ("zoom" 1.3+) puts "focus" on the face, never above it. "move" one of push, pull, pan_left, pan_right, punch; "focus" [x, y] on faces; "fade":
  true on the first shot of a new time of day; "w" relative length.
- "style": copy the example's style string exactly. "img_dir": "tools/longform/NAME".
- "youtube": "title" = the title of packaging variant A (below).
  "description" in this order: 2-4 lines that retell the cold open as a vivid present-tense teaser with the
  year, place and protagonist's name, ending on the open question (this is what people read under the video, so it
  must make them want to watch, not list keywords); one line that names the old rule, custom or object at the heart
  of the story; a bullet list "এই ভিডিওতে:" naming the customs, foods, places or objects shown (the words people
  search for); the placeholder CHAPTERS on its own line; the placeholder RELATED on its own line; the comment
  question; the placeholder SUBSCRIBE on its own line; one English paragraph retelling the premise with
  romanised Bengali search terms; the AI disclosure line like the example; 5-6 hashtags ending with #গল্পজানলা.
  "tags": 18-24 tags, under 450 characters in total: the story's own title and hook phrase first, then Bengali
  search phrases (for "bhoot": ভূতের গল্প, গ্রামবাংলার ভূতের গল্প, ভৌতিক গল্প; for "sekal": সেকালের গল্প, বাংলা গল্প,
  সেকালের বাংলা), then romanised and English ones (bhuter golpo, bengali horror story / bangla golpo, old bengal),
  ending with "golpo janla" and "গল্পজানলা".
  "comment": the first comment the channel posts: a warm question that invites viewers to share their own family's
  story about this custom or belief (1-2 sentences, 1 emoji).
- "short": a vertical teaser Short cut from the episode: {"scenes": [ids of 2-4 scenes, usually the cold open and
  the first turn, 25-50 seconds of narration in total, never the ending], "title": a 40-70 character hook that is
  not the long video's title, ending with one emoji}. The Short ends on the open question and sends viewers to the
  full story.
- "extra_shorts": 2 more Shorts from OTHER cliffhanger moments in the middle of the story, same format as "short"
  ({"scenes": [2-6 consecutive scene ids, 25-50 seconds], "title": a different 40-70 character hook + 1 emoji}),
  not overlapping the main Short or each other, each ending on a question or a threat, never the ending.
- "packaging": exactly 3 variants (A, B, C) of title + thumbnail, each built on a DIFFERENT emotional moment of
  the story: A = the central mystery or stakes (what the viewer must stay to find out), B = the peak moment itself,
  C = the emotional payoff or a surprising custom. Each variant:
  {"title": ..., "lines": [[1-2 words, "yellow"], [1-3 words, "white"]], "art": {"p": English prompt, "chars": [...]},
   "mark": "?" or omitted}.
  Title rules (what works in this niche): a full spoken sentence of 45-85 characters before "| " with the
  setting first and the twist second, joined by "…" ("শীতের পিকনিকে গেলাম ছ'জন… ছবিতে উঠল সাতজন",
  "ঘটক বলেছিল বর ছাব্বিশ, শুভদৃষ্টিতে কনে দেখল পঞ্চাশের বুড়ো!"); concrete numbers, names and objects beat
  adjectives; end the sentence with one emoji (😨 for "bhoot", 😢 or 😲 for "sekal"); then "| " and the series
  label: "<the ghost's Bengali name> | Bhuter Golpo" for "bhoot" (e.g. "কানাভুলো | Bhuter Golpo"), "সেকালের গল্প"
  for "sekal". Bengali only: no English translation of the title. Vary the opening
  shape from episode to episode (the validator rejects a title whose first two words repeat any of the last 6, or
  a third era opener in a row); pick the shape that suits the story:
    era + everyday moment: "৭০-এর দশকে শীতের রাতে মাছ ধরা… ধরা হলো বারোটা, বাড়ি এলো একটা" (at most 1 in 3
    titles; never "৯০-এর দশকে", which is another channel's signature)
    time + place: "রাত দুটোয় রেলগেটের গুমটিঘরে…"; a count: "তিন রাত ঠিক দুটোয় দরজায় টোকা…"
    a quoted line: "'এবার আসবি তো?' তিন বছর ঠাকুমার চিঠি…"; a question: "কানাভুলোয় ধরলে কী করতে হয়?…"
    a person or relation: "নতুন বউদির ছায়া পড়ে না পুকুরের জলে…"; for "sekal" a then-and-now contrast:
    "রেল আসার আগে চিঠি আসতো রানারের পিঠে…", "ফ্রিজ ছিল না, তবু…".
    For "sekal" a plain sentence of vivid concrete details without an emoji also works ("রুপোর থালায় একান্ন
    পদ সাজিয়ে জামাইকে খাওয়াতেন শাশুড়ি…"); alternate it with the emoji form.
  For "sekal", end the description with a line "দ্রষ্টব্য: …" that says which people are invented, which details
  are hearsay ("শোনা যায়") and which come from real accounts: history viewers trust channels that say so. At most 100
  characters in all. Never promise anything the story does not show.
  For "bhoot" the setting half should be an everyday family moment most viewers lived as children (winter
  holidays at the mama-bari, sharing one quilt, a picnic, a village fair, load-shedding, exam night, a wedding
  night, the last train) and match the season of publication (December-February: শীতের রাত, লেপ, খেজুর রস,
  পিকনিক, মেলা; monsoon: বৃষ্টির রাত, পুকুর, বান); the twist half is ONE countable or visible impossibility
  ("এক লেপে পাঁচজন, পা ছ'জোড়া", "সাতজন মানুষ, দেওয়ালে চারটে ছায়া"). In 2026 this exact shape took a new Bengali
  ghost channel from 0 to 14 million views in five weeks.
  For "sekal" the setting half should carry the real-life curiosity people click for: how Bengalis lived or
  managed without something we take for granted, a forgotten job, a journey that took weeks ("ফ্রিজ ছিল না…",
  "রেলের আগে পায়ে হেঁটে পুরী…", "ডাক-হরকরা রাতের জঙ্গলে ঘুঙুর বেঁধে ছুটত কেন?"), then the human twist.
  Thumbnail text rules: 2-5 Bengali words in total, never repeating the title's words; it adds the missing half
  (title = stakes, thumbnail = the moment, or the reverse); keep each line short so the letters are huge. The
  strongest text is often a short spoken line from the story's scariest or most moving moment, as if the figure
  in the picture says it ("একটা মাছ দিবি?"); avoid regional words a Kolkata or Dhaka viewer may not know.
  Art prompt rules: one dominant subject in extreme close-up with a strong readable emotion (fear, awe, tears,
  shock), placed in the right 55% of the frame, the left 40% plain and calm for text (a soft misty deep-blue or
  warm-brown background, not pitch black); warm lantern or firelight on the faces, bright readable colours, the
  whole picture clear at a glance and never murky (the winning thumbnails in this niche are 30-100% brighter than
  dark night paintings); when the hook is a count or an impossible detail (six pairs of feet, two brides, one
  shadow for two people), SHOW that detail plainly in the art and put the number in the thumbnail text; restate the characters' clothing; 1-3 characters, named in "chars".
  For "bhoot", variant A MUST show the ghost or threat itself, clearly visible and frightening but never gory
  (a gaunt figure, a glowing eye, long wet hair, a reaching hand), alone or right behind its victim: a scared
  face without the threat does not get clicked. Ask for realistic painted faces, "not cartoon, not chibi";
  children must look their real age, never like toddlers. Small props (a basket, a letter) vanish at phone size:
  make the one object that matters large and lit.
- "badge": 1-3 words that fix the time and place, like "১৯৩০ · কলকাতা" (shown on "sekal" thumbnails only;
  a ghost thumbnail stays uncluttered)."""


def validate(ep):
    assert isinstance(ep, dict) and ep.get("scenes") and ep.get("characters") and ep.get("youtube")
    words = sum(len(s["narration_bn"].split()) for s in ep["scenes"])
    test = bool(ep.get("test"))  # a short format test (owner, 23 Dec 2026: the cartoon test), about 4 minutes
    lo, hi = (380, 700) if test else (860, 1120)
    assert lo <= words <= hi, f"{words} words (target {'420-650' if test else '900-1050'})"
    assert (20 if test else 40) <= len(ep["scenes"]) <= 64, f"{len(ep['scenes'])} scenes"
    assert ep.get("series") in SERIES, "series must be bhoot or sekal"
    ids, painted = set(), set()
    for s in ep["scenes"]:
        assert s.get("mood") in MOODS and s.get("shots"), s.get("id")
        assert re.search(r"[ঀ-৿]", s["narration_bn"])
        for f in s.get("sfx", []):
            assert f["kind"] in SFX, f["kind"]
        amb = s.get("amb") or []
        for k in ([amb] if isinstance(amb, str) else amb):
            assert k in AMB, k
        pos = 0
        for ln in s.get("lines", []):
            assert ep.get("voice_cast", {}).get(ln["who"]) in VOICES or ln["who"] in VOICES, f'scene {s["id"]}: {ln["who"]} has no voice'
            i = s["narration_bn"].find(ln["say"], pos)
            assert i >= 0, f'scene {s["id"]}: line not in narration (in order): {ln["say"][:30]}'
            pos = i + len(ln["say"])
            assert ln.get("tone") in (None, "scared", "crying", "whispers", "sad", "angry", "shouting", "laughing",
                                      "excited", "nervous", "tired", "softly"), ln
        assert len(s.get("texts", [])) <= 1, f'scene {s["id"]}: at most one on-screen text'
        for x in s.get("texts", []):
            assert 1 <= len(x["text"].split()) <= 4 and x.get("pos", "top_left") in POP_POS, x
        for sh in s["shots"]:
            assert sh["id"] not in ids, sh["id"]
            if sh.get("reuse"):  # a new framing of an earlier picture
                assert sh["reuse"] in painted, f'{sh["id"]} reuses {sh["reuse"]}, which is not an earlier picture'
                sh.pop("p", None)
            else:
                assert sh.get("p"), sh["id"]
                painted.add(sh["id"])
            ids.add(sh["id"])
            assert all(c in ep["characters"] for c in sh.get("chars", [])), sh
            sh["move"] = sh.get("move") if sh.get("move") in MOVES else "push"
    assert ep.get("setting") and re.search(r"1[6-9]\d\d|20\d\d", ep["setting"]), "setting: place, district, state and year"
    for c, d in ep["characters"].items():
        assert re.search(r"\d+|year-old|of (twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)", d) and " wearing" in d, \
            f"character {c}: give the age and then ', wearing' the clothes"
    quiet = 0.0  # a tense night or storm stretch needs a spot sound every 30-45 s
    for s in ep["scenes"]:
        amb = s.get("amb") or []
        amb = [amb] if isinstance(amb, str) else amb
        if set(amb) & {"crickets", "frogs", "wind", "rain"} and s["mood"] in ("mystery", "hush", "reveal"):
            sec = len(s["narration_bn"].split()) / 2.1 + float(s.get("gap", 0.7))
            quiet = 0.0 if s.get("sfx") else quiet + sec
            assert quiet <= 60, f'scene {s["id"]}: over a minute of night with no spot sound (owl, jackal, dog, steps)'
        else:
            quiet = 0.0
    assert (24 if test else 54) <= len(ids) <= 84, f"{len(ids)} shots (target 60-78)"
    assert (16 if test else 30) <= len(painted) <= 48, f"{len(painted)} new pictures (target 32-38)"
    seq = [sh for s in ep["scenes"] for sh in s["shots"]]

    def recut(a, b):  # same picture back to back is fine only as a real cut: punch-in/out or a jump to another part
        fa, fb = a.get("focus") or [0.5, 0.45], b.get("focus") or [0.5, 0.45]
        return (abs((a.get("zoom") or 1.0) - (b.get("zoom") or 1.0)) >= 0.25
                or abs(fa[0] - fb[0]) + abs(fa[1] - fb[1]) >= 0.2)
    assert all((a.get("archive") or a.get("reuse") or a["id"]) != (b.get("archive") or b.get("reuse") or b["id"]) or recut(a, b)
               for a, b in zip(seq, seq[1:])), "the same picture twice in a row without a real reframing"
    from collections import Counter
    over = [k for k, n in Counter(sh["reuse"] for s in ep["scenes"] for sh in s["shots"]
                                       if sh.get("reuse") and not sh.get("archive")).items() if n > 3]
    assert not over, f"pictures reused more than 3 times: {over}"
    variety(ep)
    pk = ep["packaging"]
    assert len(pk) == 3, "3 packaging variants"
    for v in pk:
        head = v["title"].split("|")[0].strip()
        assert 35 <= len(head) <= 88 and len(v["title"]) <= 100, v["title"]
        assert 1 <= len(v["lines"]) <= 2 and sum(len(t.split()) for t, _ in v["lines"]) <= 5, v["lines"]
        assert v["art"]["p"] and all(c in ep["characters"] for c in v["art"].get("chars", [])), v
    ep["youtube"]["title"] = pk[0]["title"]
    assert "RELATED" in ep["youtube"]["description"] and "CHAPTERS" in ep["youtube"]["description"]
    assert ep["youtube"].get("comment"), "youtube.comment"
    sc_ids = [s["id"] for s in ep["scenes"]]
    short = ep.get("short") or {}
    assert short.get("title") and 2 <= len(short.get("scenes", [])) <= 5, "short"
    assert all(i in sc_ids for i in short["scenes"]) and sc_ids[-1] not in short["scenes"], short
    assert 20 <= sum(len(s["narration_bn"].split()) for s in ep["scenes"] if s["id"] in short["scenes"]) <= 130, \
        "short: 25-50 seconds of narration"
    used = set(short["scenes"])
    for x in ep.get("extra_shorts", []):
        assert x.get("title") and 2 <= len(x.get("scenes", [])) <= 6, "extra_shorts"
        assert all(i in sc_ids for i in x["scenes"]) and not set(sc_ids[-3:]) & set(x["scenes"]), x
        assert not used & set(x["scenes"]), "extra_shorts overlap another Short"
        used |= set(x["scenes"])
        assert 20 <= sum(len(s["narration_bn"].split()) for s in ep["scenes"] if s["id"] in x["scenes"]) <= 130, \
            "extra_shorts: 25-50 seconds of narration each"


REVIEW = """You are the story editor of a Bengali YouTube story channel. Review the draft episode below as a strict
editor, then return the improved episode. Work through this checklist and fix every problem you find:
1. Hook: does scene 0 make a viewer need to keep watching? Is its question clearly paid off near the end?
2. Retention: something new happens or is revealed at least every 40-60 seconds; cut filler, repetition and any
   sentence that only restates the previous one; no slow stretch before the first turn. Check the first minute
   scene by scene: if any scene before 1:00 is calm setup with no tension, rewrite it or move it later; the
   first eerie or surprising event of the main story must come before 0:50.
3. Character: one protagonist with a clear want or fear; other characters distinct; emotions shown through
   actions and sensory detail, not named.
4. Language for the voice: natural spoken Kolkata চলিত Bengali; short sentences; no সাধু forms. The narration is
   read by a text-to-speech voice, so write words the way they are said: use "এলো" not "এল", "হলো" not "হল",
   "গেলো"/"গেল" only where unambiguous; avoid a bare verb stem followed by "না" that can be read as one long word
   (prefer "এলো না", or rephrase as "আসেনি"); write numbers and years as Bengali words only where a reader
   would say them that way; no English words, abbreviations or symbols in narration_bn.
5. Facts: period details must be right for that place and year; remove anything you are not sure of; no
   invented famous names, dates or statistics; nothing anachronistic in narration or image prompts.
6. Pictures: each shot prompt matches what the narration says at that moment, restates the characters' clothes,
   and never needs text, signs or numbers to work.
7. Packaging: titles and thumbnail text promise only what the story shows; titles follow the rules (a full
   sentence with a concrete, countable twist; series label after "|"); the description opens with a teaser,
   not keywords; the Short's scenes end on the open question and work without the rest of the story.
8. Ending: one reflective line, then the comment question.
9. Variety: the story, hook pattern, title shape and the opening lines of scenes 1 and 2 must not repeat the
   channel's recent episodes (listed below);
   YouTube does not monetise near-identical templated videos, so each episode needs its own idea.
Keep the JSON format and every rule of the original instructions (word count, scene and shot counts, ids).
Return only JSON: the full revised episode, plus "review_notes": a list of the changes you made and why."""


ERA = re.compile(r"^\S*(?:-এর দশকে|সালে)|^\S+ বছর আগে|^\S+ বছর আগের")


def _recent_eps(exclude_title: str, n: int = 6) -> list[dict]:
    """The last n episodes in publishing order (published, then queued), other than this one."""
    pub = json.loads((LF / "published.json").read_text()) if (LF / "published.json").exists() else {}
    names = list(pub) + [x for x in (LF / "queue.txt").read_text().split() if x not in pub]
    eps = []
    for x in names:
        f = LF / "episodes" / f"{x}.json"
        if f.exists():
            e = json.loads(f.read_text())
            if e.get("title") != exclude_title:
                e["_yt"] = pub.get(x, {}).get("title") or e.get("youtube", {}).get("title", "")
                eps.append(e)
    return eps[-n:]


def variety(ep):
    """Titles and openings must not repeat the shape of the channel's recent episodes."""
    words = lambda t, k=2: " ".join(re.sub(r"[‘’'\"…,?!।]", " ", t).split()[:k])
    recent = _recent_eps(ep.get("title", ""))
    sc = {s["id"]: s for s in ep["scenes"]}
    s1, s2 = sc.get(1, {}).get("narration_bn", ""), sc.get(2, {}).get("narration_bn", "")
    assert "ফিরে যাই" not in s1, "scene 1: no 'চলুন, ফিরে যাই…' formula; vary the opening line"
    assert not re.match(r"^(উনিশশো|আঠারোশো|\S+ সাল)|^\S+ \S+, \S+ মাস", s2), "scene 2 must not open with the date"
    for r in recent:
        rs = {s["id"]: s["narration_bn"] for s in r["scenes"]}
        assert words(s1, 3) != words(rs.get(1, ""), 3), f"scene 1 opens like a recent episode: {words(s1, 3)}"
        assert words(s2, 2) != words(rs.get(2, ""), 2), f"scene 2 opens like a recent episode: {words(s2, 2)}"
    titles = [v["title"] for v in ep.get("packaging", [])][:1] or [ep.get("youtube", {}).get("title", "")]
    for t in titles:
        for r in recent:
            assert words(t) != words(r["_yt"]), f"title opens like a recent one: {r['_yt'][:40]}"
        last = [r["_yt"] for r in recent[-2:]]
        assert not (ERA.match(t) and len(last) == 2 and all(ERA.match(x) for x in last)), "third era opener in a row"


def recent_titles(n: int = 12) -> str:
    pub = LF / "published.json"
    titles = [v.get("title", "") for v in json.loads(pub.read_text()).values()][-n:] if pub.exists() else []
    return "Recent episodes of the channel (do not repeat their stories or hooks):\n" + "\n".join(
        f"- {t}" for t in titles if t)


def example_episode() -> dict:
    """The finished wedding episode, with the fields added since it was made, as the format example."""
    ex = json.loads((LF / "episodes/biye_1930.json").read_text())
    tspec = json.loads((LF / "episodes/biye_1930_thumb.json").read_text())
    ex["badge"] = tspec["badge"]
    ex["packaging"] = [{k: v[k] for k in ("title", "lines", "art", "mark") if k in v} for v in tspec["variants"]]
    ex["series"] = "sekal"
    y = ex["youtube"]
    if "RELATED" not in y["description"]:
        y["description"] = y["description"].replace("CHAPTERS", "CHAPTERS\n\nRELATED")
    y.setdefault("comment", "আপনার ঠাকুমা-দিদিমার বিয়ের কোন গল্প আজও বাড়িতে বলা হয়? কমেন্টে লিখে জানান 🙏")
    ex["short"] = {"scenes": [s["id"] for s in ex["scenes"][:2]],
                   "title": "পান পাতা সরাতেই প্রথম দেখা… সারাজীবনের সঙ্গী কে? 😲"}
    for sc in ex["scenes"]:  # show the reuse form once
        if len(sc["shots"]) >= 2 and sc is not ex["scenes"][0]:
            first = sc["shots"][0]
            sc["shots"].append({"id": first["id"] + "b", "reuse": first["id"], "focus": [0.45, 0.35], "zoom": 1.35,
                                "move": "push"})
            break
    return ex


def review(ep: dict, name: str) -> dict:
    """Second pass: an editor critiques the draft against a checklist and returns a revised, validated episode."""
    from bvg.config import load_config
    from bvg.llm import LLM
    prompt = (f"{RULES.replace('NAME', name)}\n\n{recent_titles()}\n\nDraft episode:\n{json.dumps(ep, ensure_ascii=False)}")
    out = LLM(load_config(None)).complete(prompt, REVIEW, temperature=0.4, json_mode=True, max_tokens=32000,
                                          validate=validate)
    return out


def write(topic: str, name: str) -> Path:
    from bvg.config import load_config
    from bvg.llm import LLM
    example = example_episode()
    prompt = (f"Example episode (topic: a Bengali wedding around 1930):\n{json.dumps(example, ensure_ascii=False)}\n\n"
              f"{RULES.replace('NAME', name)}\n\n{recent_titles()}\n\n"
              f"Write a new episode on this topic: {topic}\nEpisode name: {name}")
    ep = LLM(load_config(None)).complete(prompt, SYSTEM, temperature=0.8, json_mode=True, max_tokens=32000,
                                         validate=validate)
    try:  # the editor pass; the draft stands if every provider fails
        ep = review(ep, name)
    except Exception as e:  # noqa: BLE001
        print(f"script review skipped: {e}", file=sys.stderr)
    notes = ep.pop("review_notes", [])
    if notes:
        (LF / "episodes" / f"{name}_review.md").write_text("# Script review\n\n" + "\n".join(f"- {n}" for n in notes) + "\n")
    ep["style"], ep["img_dir"] = example["style"], f"tools/longform/{name}"
    ep.setdefault("seed", int(hashlib.sha1(name.encode()).hexdigest(), 16) % 997)  # own picture/sound randomness
    pk, badge = ep.pop("packaging"), ep.pop("badge", "")
    ep["thumb_art"] = [{"id": f"t{i + 1}", "p": v["art"]["p"], "chars": v["art"].get("chars", [])}
                       for i, v in enumerate(pk)]
    (LF / "episodes" / f"{name}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1))
    variants = [{"art": f"tools/longform/{name}/t{i + 1}.jpg", "focus": [0.5, 0.4], "text_side": "left",
                 "lines": v["lines"], "title": v["title"], **({"mark": v["mark"]} if v.get("mark") else {})}
                for i, v in enumerate(pk)]
    if ep.get("series") == "bhoot":  # the ghost and the line carry it; a date badge is clutter
        badge = ""
    (LF / "episodes" / f"{name}_thumb.json").write_text(json.dumps({"badge": badge, "variants": variants},
                                                                   ensure_ascii=False, indent=1))
    return LF / "episodes" / f"{name}.json"


if __name__ == "__main__":
    print(write(sys.argv[1], sys.argv[2]))
