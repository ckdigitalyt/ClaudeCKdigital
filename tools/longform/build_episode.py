"""Build a long-form episode end to end from one episode file.

    python tools/longform/build_episode.py EPISODE.json OUTDIR [--voice-only] [--no-render]

EPISODE.json (see tools/longform/episodes/biye_1930.json):
  title, title_sub, style, characters, char_base, img_dir, seed
  scenes: [{id, narration_bn, gap (silence after, s), mood, mood2, mood2_at (0..1 of the scene),
            sfx: [{kind, at (s from scene start), gain}], amb (sound bed(s) under the scene: crickets|wind|rain|water|frogs|hut_night|morning), amb_gain, place (lower-third text), chapter (chapter name),
            card (true: the title card plays in this scene's trailing gap),
            shots: [{id, p, chars, move, focus, zoom, fade, w (relative length)}]}]
  youtube: {title, description (CHAPTERS placeholder), tags}
Steps: voice (Maya, bvg.tts) -> narration with per-scene pauses -> phrase timings -> shot timings ->
score cues -> render (tools/short/make_short.py) -> chapters + metadata.
Subtitles are NOT burned into the picture (they clashed with YouTube's CC): captions.srt is uploaded as the
Bengali caption track instead, which viewers can switch on and search can index. "burn_subs": true restores them. Images come from images_cf.py.
"""
from __future__ import annotations

import json
import random
import re
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SR = 48000


# Night sound that breathes (owner, 19 Dec 2026: a cricket bed at one level for minutes is monotonous).
BED_MOOD = {"hush": 1.15, "mystery": 1.0, "dawn": 0.8, "farewell": 0.75, "reveal": 0.4, "festive": 0.6, "outro": 0.7}
NIGHT = {"crickets", "frogs"}
SPOTS = [("owl", 0.07, 0.12), ("jackal", 0.05, 0.09), ("dog_howl", 0.04, 0.07), ("owl", 0.05, 0.09)]


def night_spots(sfx: list, pauses: list, rng: random.Random, kinds=None) -> list:
    """Distant owls, jackals and dogs in the pauses of long night stretches: one every 30-55 s, never within
    20 s of a sound the script already placed, never the same kind twice in a row, panned left or right."""
    spots = [s for s in SPOTS if not kinds or s[0] in kinds]  # e.g. no stray jackals where jackals tell the hour
    taken = [f["t"] for f in sfx]
    out, last_t, last_kind, gap = [], -1e9, None, rng.uniform(30, 55)
    for a, b in pauses:
        if a - last_t < gap or any(abs(a - x) < 20 for x in taken):
            continue
        kind, g0, g1 = rng.choice([s for s in spots if s[0] != last_kind] or spots)
        out.append({"kind": kind, "t": round(a + rng.uniform(0, max(0.0, b - a - 0.5)) * 0.5, 2),
                    "gain": round(rng.uniform(g0, g1), 3), "pan": round(rng.choice([0.2, 0.3, 0.7, 0.8]), 2)})
        last_t, last_kind, gap = a, kind, rng.uniform(30, 55)
    return out


def greenlit() -> set[str]:
    f = Path(__file__).resolve().parent / "greenlit.txt"
    return {ln.split("|")[0].strip() for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#")} \
        if f.exists() else set()


VOICE_LOCK = Path(__file__).resolve().parent / "voice_locked.json"


def voiced_before() -> set[str]:
    return set(json.loads(VOICE_LOCK.read_text())) if VOICE_LOCK.exists() else set()


def script_hash(ep: dict) -> str:
    """What the voice actually reads: narration, speaker turns and cast. Titles and pictures are not part of it."""
    import hashlib
    read = [[s["narration_bn"], s.get("lines", [])] for s in ep["scenes"]] + [ep.get("voice_cast", {})]
    return hashlib.sha1(json.dumps(read, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def check_voice_lock(name: str, ep: dict, missing: int) -> None:
    """Once an episode is voiced its script is final (owner, 24 Dec 2026: ElevenLabs is too costly to pay twice).
    Stops the build when the words changed, or when saved takes are gone and would have to be bought again."""
    locked = json.loads(VOICE_LOCK.read_text()) if VOICE_LOCK.exists() else {}
    if name not in locked or os.environ.get("REVOICE_OK") == name:
        return
    if locked[name] != script_hash(ep):
        raise SystemExit(f"{name} is already voiced: its script is final. Put the narration back, or ask the owner "
                         f"and set REVOICE_OK={name}")
    if missing:
        raise SystemExit(f"{name}: {missing} saved voice takes are missing; buying them again needs the owner's OK "
                         f"(REVOICE_OK={name})")


def lock_voice(name: str, ep: dict) -> None:
    locked = json.loads(VOICE_LOCK.read_text()) if VOICE_LOCK.exists() else {}
    locked[name] = script_hash(ep)
    VOICE_LOCK.write_text(json.dumps(locked, ensure_ascii=False, indent=1) + "\n")


def missing_takes(ep: dict, out: Path) -> int:
    from bvg.config import load_config
    from bvg.tts import _scene_files
    cfg = load_config(None)
    cfg["tts"]["pauses"] = PAUSES
    cfg["_voice_cast"] = ep.get("voice_cast", {})
    return sum(not all(f.exists() for f in _scene_files(sc, "eleven", cfg, out / "clips")[1:]) for sc in ep["scenes"])


PAUSES = {"sentence": 0.5, "question": 0.6, "clause": 0.22, "semicolon": 0.35}


def apply_voice_patches(name: str, ep: dict, out: Path, root: Path | None = None) -> list[int]:
    """Put repaired scene recordings (voice_patch/<episode>/<scene id>.wav + .json, same words) over the cached takes."""
    import shutil
    from bvg.config import load_config
    from bvg.tts import _scene_files
    cfg = load_config(None)
    cfg["tts"]["pauses"] = dict(PAUSES)
    cfg["_voice_cast"] = ep.get("voice_cast", {})
    done = []
    for sc in ep["scenes"]:
        src = (root or Path(__file__).resolve().parent / "voice_patch") / name / f"{sc['id']}.wav"
        if not src.exists():
            continue
        _, wav, meta = _scene_files(sc, "eleven", cfg, out / "clips")
        info = json.loads(src.with_suffix(".json").read_text())
        if info["text"] != sc["narration_bn"]:
            raise SystemExit(f"{name}: the voice patch of scene {sc['id']} was made for other words")
        wav.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, wav)
        meta.write_text(json.dumps({"wav": str(wav), "duration": info["duration"], "engine": "eleven",
                                    "sentences": info["sentences"]}, ensure_ascii=False))
        done.append(sc["id"])
    if done:
        print(f"  repaired recordings used for scenes {done}", flush=True)
    return done


def voice(ep, out: Path):
    from bvg.config import load_config
    from bvg.tts import synthesize
    cfg = load_config(None)
    cfg["tts"]["pauses"] = dict(PAUSES)
    if os.environ.get("TTS_ENGINES"):  # e.g. TTS_ENGINES=eleven for a test voicing
        cfg["tts"]["engines"] = os.environ["TTS_ENGINES"].split(",")
    script = {"title": ep["title"], "voice_cast": ep.get("voice_cast", {}),
              "scenes": [{"id": s["id"], "narration_bn": s["narration_bn"], **({"lines": s["lines"]} if s.get("lines") else {})}
                         for s in ep["scenes"]]}
    synthesize(script, cfg, out / "clips")
    (out / "voiced.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
    return script


def _split(t0, t1, text, max_chars=42):
    """Split a long sentence at commas / semicolons into subtitle-sized pieces timed by length."""
    import re
    if len(text) <= max_chars:
        return [(t0, t1, text)]
    bits = [b.strip() for b in re.split(r"(?<=[,;:।?!])\s+", text) if b.strip()]
    pieces, cur = [], ""
    for b in bits:  # merge tiny pieces
        if cur and len(cur) + len(b) + 1 > max_chars:
            pieces.append(cur)
            cur = b
        else:
            cur = (cur + " " + b).strip()
    pieces.append(cur)
    tot = sum(len(x) + 4 for x in pieces)
    out, acc = [], 0
    for x in pieces:
        a = t0 + (t1 - t0) * acc / tot
        acc += len(x) + 4
        out.append((a, t0 + (t1 - t0) * acc / tot - (0.12 if x is not pieces[-1] else 0), x))
    return out


def assemble(ep, voiced, out: Path):
    """Concatenate scene clips with each scene's own pause; return absolute phrase + scene timings."""
    parts, phrases, scenes, t = [], [], [], 0.0
    for s, v in zip(ep["scenes"], voiced["scenes"]):
        a = v["audio"]
        meta = json.loads(Path(a["wav"]).with_suffix(".json").read_text()) if Path(a["wav"]).with_suffix(".json").exists() else None
        sents = (meta or {}).get("sentences") or a.get("sentences") or [{"start": 0, "end": a["duration"], "text": s["narration_bn"]}]
        for b in sents:
            for p0, p1, txt in _split(b["start"], b["end"], b["text"]):
                phrases.append({"scene": s["id"], "t0": round(t + p0, 2), "t1": round(t + p1, 2), "text": txt})
        gap = float(s.get("gap", 0.7))
        scenes.append({"id": s["id"], "t0": round(t, 2), "speech_end": round(t + a["duration"], 2),
                       "t1": round(t + a["duration"] + gap, 2)})
        parts += [a["wav"], gap]
        t += a["duration"] + gap
    import numpy as np
    import soundfile as sf
    sr, chunks = None, []
    for p in parts:
        if isinstance(p, float):
            chunks.append(np.zeros(int(round(p * sr)), np.float32))
        else:
            y, r = sf.read(p, dtype="float32")
            y = y.mean(1) if y.ndim > 1 else y
            if sr is None:
                sr = r
            assert r == sr, "clips at different sample rates"
            chunks.append(y)
    sf.write(out / "narration.wav", np.concatenate(chunks), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out / "narration.wav"), "-c:a", "libmp3lame",
                    "-b:a", "160k", str(out / "narration.mp3")], check=True)
    return phrases, scenes, t


def rotation(ep) -> int:
    """Position of the episode in publishing order (published + queue): neighbours get different music variants."""
    lf = ROOT / "tools" / "longform"
    names = list(json.loads((lf / "published.json").read_text())) if (lf / "published.json").exists() else []
    names += [n for n in (lf / "queue.txt").read_text().split() if n not in names]
    for i, n in enumerate(names):
        f = lf / "episodes" / f"{n}.json"
        if f.exists() and json.loads(f.read_text()).get("title") == ep.get("title"):
            return i
    return int(ep.get("seed", 3))


RECUTS = ([1.32, 1.4], [1.08, 1.16], [1.5, 1.42], [1.18, 1.1])  # closer / wider framings of the same picture


def quicken(shots: list, total: float, until: float = 75.0, max_len: float = 4.5) -> list:
    """Opening pace (22 Dec 2026, from the retention curves: 35% of Suggested viewers left by 25 s and 55-65% by
    50 s while one picture stayed up 9-12 s). In the first `until` seconds a shot longer than max_len becomes
    several cuts of ~3.5 s on the same picture, each a different framing, so the eye gets something new."""
    out = []
    for i, d in enumerate(shots):
        t1 = shots[i + 1]["t0"] if i + 1 < len(shots) else total
        L = t1 - d["t0"]
        if d["t0"] >= until or L <= max_len:
            out.append(d)
            continue
        n = max(2, round(L / 3.5))
        fx, fy = d.get("focus", [0.5, 0.4])
        for k in range(n):
            x = dict(d)
            x["t0"] = round(d["t0"] + L * k / n, 2)
            if k:
                x.pop("fade", None)
                x["cut"] = True  # a new framing of the same picture: a clean cut (a dissolve shows a double image)
                x["zoom"] = list(RECUTS[(k - 1) % len(RECUTS)])
                x["move"] = "punch" if k % 2 else "push"
                x["focus"] = [min(0.8, max(0.2, fx + (0.08 if k % 2 else -0.08))), fy]
            out.append(x)
    return out


LIGHT_WORDS = ("lantern", "lamp", "candle", "diya", "flame", "fire", "hearth", "clay oven", "bulb", "torch")
def _has(text: str, words) -> bool:
    """Whole-word match ("woven" is not an oven, "roommate" is not a room)."""
    return any(re.search(rf"\b{re.escape(w)}s?\b", text) for w in words)


SKY_WORDS = ("sky", "clouds", "rooftop", "lane", "street", "courtyard", "river bank", "paddy field")
NIGHT_WORDS = ("night", "indoors", "inside", "bedroom", "room", "kitchen", "no sky", "power cut", "darkness")
LIVE_WORDS = ("man", "men", "woman", "women", "boy", "girl", "people", "child", "children", "widow", "bride",
              "groom", "villager", "villagers", "person", "family")


WATER_WORDS = ("pond", "river", "sea", "ocean", "lake", "canal", "ghat", "water's edge", "marsh", "rice field flooded")
TREE_WORDS = ("tree", "bamboo", "palm", "banyan", "peepal", "bel tree", "banana", "grove", "orchard", "branches")
OUTDOOR_WORDS = ("outside", "outdoors", "courtyard", "field", "lane", "village path", "pond", "river", "garden",
                 "grove", "sky", "bank", "yard", "sea", "ocean")
GHOST_WORDS = ("ghost", "spirit", "shakchunni", "skondhokata", "petni", "bhoot")


def open_sky(img: str) -> bool:
    """True when the top of the picture really is bright, calm sky. Birds were once drawn over clay saucers, a brick
    wall and a night street because the words "lane" or "sky" were in the description (ice video, 24 Dec 2026)."""
    import cv2
    im = cv2.imread(str(img))
    if im is None:
        return False
    g = cv2.cvtColor(cv2.resize(im, (640, 360))[:100], cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(g, 50, 130)
    calm = [g[y:y + 50, x:x + 40].mean() > 105 and e[y:y + 50, x:x + 40].mean() < 0.03 * 255
            for y in (0, 50) for x in range(0, 640, 40)]
    return bool(sum(calm) >= 0.6 * len(calm))


def live_extras(pp: str, ep: dict, o: dict) -> dict:
    """Looping motion that the picture's own description calls for (23 Dec 2026)."""
    outdoor = _has(pp, OUTDOOR_WORDS) and not _has(pp, ("inside", "indoors", "bedroom", "kitchen", "room"))
    night = _has(pp, ("night", "moonlight", "moonlit", "midnight", "dark", "stars", "starry"))
    ghosts = {n for n, v in ep.get("voice_cast", {}).items() if v == "GHOST"}
    return {"water": _has(pp, WATER_WORDS) and outdoor,
            "wind": _has(pp, TREE_WORDS) and outdoor,
            "stars": outdoor and night and _has(pp, ("stars", "starry", "night sky", "sky")),
            # ghost nights, and wherever the picture itself has mist (cold vapour off ice, a misty winter river)
            "fog": (outdoor and night and ep.get("series") == "bhoot" and ep.get("format") != "cartoon") or
                   (ep.get("format") == "documentary" and _has(pp, ("mist", "misty", "cold vapour"))),
            "fireflies": _has(pp, ("firefly", "fireflies", "jonaki")),
            # float only when the ghost is the only figure (a cut-out of a person would float with it)
            # moving light: a carried lantern swings its light; a night window lets in moonlight (a shot can place
            # it with "light": {"window": [fx, fy]}); a dusk picture darkens as we watch
            "sway": _has(pp, ("lantern", "hurricane lamp", "lamp", "torch")) and
                    _has(pp, ("holding", "holds", "carrying", "carries", "raising", "raises", "holding up", "lifts")),
            "window": ((o.get("light") or {}).get("window") or
                       ("auto" if _has(pp, ("window", "moonlight", "moonlit")) and night and not outdoor else None)),
            "dusk": _has(pp, ("dusk", "sunset", "twilight", "evening", "sundown")),
            "ghost": (bool(o.get("chars")) and set(o["chars"]) <= ghosts) or
                     (not o.get("chars") and _has(pp, GHOST_WORDS) and not _has(pp, LIVE_WORDS))}


EVENT_OF = {"knock": ("jolt", 0.6, 0.8), "thunder": ("lightning", 0.5, 1.0), "heartbeat": ("pulse", 4.0, 1.0),
            "footsteps": None, "drum_roll": None}


def story_events(sfx: list) -> list:
    """The picture answers the loudest story sounds: a jolt on a knock, lightning on thunder, a pulse on a
    heartbeat. Never two within 6 s, so they stay a surprise."""
    out, last = [], -1e9
    for f in sorted(sfx, key=lambda f: f["t"]):
        e = EVENT_OF.get(f["kind"]) if not f.get("bed") else None
        if e and f["t"] - last >= 6:
            out.append({"kind": e[0], "t": round(f["t"] + 0.05, 2), "dur": float(f.get("dur", e[1]) if e[0] == "pulse" else e[1]),
                        "gain": e[2]})
            last = f["t"]
    return out


def plan(ep, phrases, scenes, total, out: Path):
    shots, cues, sfx, overlays, chapters, pauses = [], [], [], [], [], []
    brng = random.Random(int(ep.get("seed", 3)) * 7919 + 1)
    card_t = None
    src = {x["id"]: x for s in ep["scenes"] for x in s["shots"] if not x.get("reuse")}
    for s, st in zip(ep["scenes"], scenes):
        span = st["t1"] - st["t0"]
        sh = s["shots"]
        tot_w = sum(x.get("w", 1.0) for x in sh)
        t = st["t0"]
        for x in sh:
            d = {k: v for k, v in x.items() if k not in ("p", "chars", "w", "reuse", "light", "archive")}
            if x.get("reuse"):  # a new framing of an earlier picture (saves the daily image allowance)
                d["img"] = f'{ep["img_dir"]}/{x["reuse"]}.jpg'
            if isinstance(d.get("zoom"), (int, float)):  # a single zoom: hold it with a slow creep
                d["zoom"] = [float(d["zoom"]), float(d["zoom"]) + 0.08]
            o = src.get(x.get("reuse"), x)  # what the picture shows decides how it comes alive
            pp = (o.get("p") or "").lower()
            d["live"] = {"people": bool(o.get("chars")) or any(f" {w}" in f" {pp}" for w in LIVE_WORDS),
                         "tremble": 1.4 if any(w in pp for w in ("paralys", "terror", "terrified")) else 0.0,
                         "lights": _has(pp, LIGHT_WORDS),
                         "birds": _has(pp, SKY_WORDS) and not _has(pp, NIGHT_WORDS)
                         and not o.get("bw_photo")
                         and open_sky(ROOT / (d.get("img") or f'{ep["img_dir"]}/{x["id"]}.jpg')),
                         **live_extras(pp, ep, o)}
            if x.get("archive"):  # a real old picture, framed (archive_frame.py): only the camera moves over it
                d["img"] = x["archive"]
                d["live"] = {"people": False, "lights": False, "birds": False, "parallax": 0}
            d["t0"] = round(t, 2)
            shots.append(d)
            t += span * x.get("w", 1.0) / tot_w
        if s.get("mood2"):
            m = st["t0"] + span * float(s.get("mood2_at", 0.5))
            cues += [{"t0": st["t0"], "t1": m, "mood": s["mood"]}, {"t0": m, "t1": st["t1"], "mood": s["mood2"]}]
        else:
            cues.append({"t0": st["t0"], "t1": st["t1"], "mood": s.get("mood", "dawn"),
                         "gain": s.get("mood_gain", 0.8 if s.get("amb") else 1.0)})  # music steps back for the night
        for f in s.get("sfx", []):
            sfx.append({**{k: v for k, v in f.items() if k != "at"}, "t": round(st["t0"] + f.get("at", 0), 2)})
        amb = s.get("amb") or []
        lvl = BED_MOOD.get(s.get("mood"), 1.0) * brng.uniform(0.78, 1.15)  # insects hush when danger is near
        for k in ([amb] if isinstance(amb, str) else amb):  # a sound bed under the whole scene (crickets, rain, ...)
            sfx.append({"kind": k, "t": round(st["t0"], 2), "dur": round(span + 1.2, 2),
                        "gain": float(s.get("amb_gain", 0.2)), "bed": True,  # about as loud as the music
                        "levels": [[round(st["t0"], 2), round(lvl, 2)]]})
        if set([amb] if isinstance(amb, str) else amb) & NIGHT and st["t1"] - st["speech_end"] >= 0.8:
            pauses.append((st["speech_end"] + 0.15, st["t1"]))  # a quiet moment for a distant night sound
        for x in s.get("texts", []):  # on-screen words that land with the narration
            t0 = st["t0"] + float(x.get("at", 0.3))
            for ph in phrases:  # exact timing: the moment the narrator reaches the words in "say"
                if x.get("say") and st["t0"] - 0.05 <= ph["t0"] < st["t1"] and x["say"] in ph["text"]:
                    k = ph["text"].index(x["say"]) / max(1, len(ph["text"]))
                    t0 = ph["t0"] + k * (ph["t1"] - ph["t0"])
                    break
            overlays.append({"text": x["text"], "t0": round(t0, 2), "t1": round(min(t0 + float(x.get("dur", 2.6)), st["t1"]), 2),
                             "style": "pop", "pos": x.get("pos", "top_left")})
        if s.get("place"):
            overlays.append({"text": s["place"], "t0": st["t0"] + 0.4, "t1": min(st["t0"] + 4.8, st["t1"]), "style": "place"})
        if s.get("card"):
            card_t = [st["speech_end"] + 0.15, st["t1"] - 0.05]
        if s.get("chapter"):
            chapters.append((st["t0"] if chapters else 0.0, s["chapter"]))
    if card_t is None:  # no scene asked for the title card: the first real pause in the first minute takes it
        for st in scenes:
            if st["t0"] > 60:
                break
            if st["t1"] - st["speech_end"] >= 1.6:
                card_t = [round(st["speech_end"] + 0.15, 2), round(st["t1"] - 0.05, 2)]
                break
    if not ep.get("slow_open"):
        shots = quicken(shots, total)
    beds, rest = {}, []
    for f in sfx:  # one continuous bed across neighbouring scenes with the same sound (no fade dip at each cut)
        if f.get("bed"):
            last = beds.setdefault(f["kind"], [])
            if last and f["t"] <= last[-1]["t"] + last[-1]["dur"] + 0.1:
                last[-1]["dur"] = round(f["t"] + f["dur"] - last[-1]["t"], 2)
                last[-1]["levels"] += f["levels"]
                continue
            last.append(dict(f))
        else:
            rest.append(f)
    rest += night_spots(rest, pauses, brng, ep.get("night_spots"))
    sfx = sorted(rest + [f for v in beds.values() for f in v], key=lambda f: f["t"])
    merged = []  # join neighbouring cues with the same mood
    for c in cues:
        if merged and merged[-1]["mood"] == c["mood"] and merged[-1].get("gain", 1.0) == c.get("gain", 1.0):
            merged[-1]["t1"] = c["t1"]
        else:
            merged.append(dict(c))
    tail = float(ep.get("tail", 6.0))
    from bvg.score import signature_len
    sig = signature_len()  # the channel's closing theme plays whole after the last line, under the end card
    if sig:
        tail = max(tail, 0.5 + sig + 0.8)
    merged[-1]["t1"] = total + (1.5 if sig else tail)  # the story music gives way to the signature
    end = ep.get("endcard", ("পরের ভিডিওতে আবার নতুন গল্প\nসাবস্ক্রাইব করে সঙ্গে থাকুন" if ep.get("series") == "bhoot"
                             else "পরের ভিডিওতে আবার নতুন গল্প\nসাবস্ক্রাইব করে সঙ্গে থাকুন"))
    overlays.append({"text": end, "t0": round(phrases[-1]["t1"] + 0.4, 2), "t1": round(phrases[-1]["t1"] + tail, 2),
                     "style": "endcard"})
    spec = {"format": "landscape", "score": "cues", "animate": ep.get("animate", True), "cues": merged, "sfx": sfx, "seed": ep.get("seed", 3),
            "events": story_events(sfx),
            "rotation": rotation(ep), **({"sting": {"t0": round(total + 0.5, 2)}} if sig else {}),
            "audio": str((out / "narration.mp3").resolve()),
            "title": ep["title"], "title_style": "card", "title_sub": ep.get("title_sub", ""), "card_t": card_t,
            "caption_style": "subtitle" if ep.get("burn_subs") else "none", "tail": tail, "grain": 0.0, "img_dir": ep["img_dir"],
            "score_gain": ep.get("score_gain", 0.42), "duck_ratio": 4, "duck_release": 600,
            "phrases": [{k: p[k] for k in ("t0", "t1", "text")} for p in phrases], "shots": shots, "overlays": overlays}
    (out / "render.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    return spec, chapters


def srt(phrases, path: Path):
    def ts(x):
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
    path.write_text("".join(f"{i + 1}\n{ts(p['t0'])} --> {ts(p['t1'] + 0.2)}\n{p['text']}\n\n" for i, p in enumerate(phrases)))


def related(ep, n: int = 3) -> str:
    """Links to the latest published episodes (same series first) and the channel playlist."""
    lf = ROOT / "tools/longform"
    pub = json.loads((lf / "published.json").read_text()) if (lf / "published.json").exists() else {}
    chan = json.loads((lf / "channel.json").read_text()) if (lf / "channel.json").exists() else {}
    items = []
    for name, v in reversed(list(pub.items())):
        if v.get("private") or v.get("held"):  # taken down, or still waiting for the owner: a dead link for viewers
            continue
        f = lf / "episodes" / f"{name}.json"
        series = json.loads(f.read_text()).get("series") if f.exists() else None
        items.append((series != ep.get("series"), v))
    items.sort(key=lambda x: x[0])  # stable: same series first, newest first within each
    lines = [f"▶ {v['title'].split('|')[0].strip()}: https://youtu.be/{v['video']}" for _, v in items[:n]]
    sys.path.insert(0, str(lf))
    from playlists import lane
    ln = lane(ep)
    series_pl = (chan.get("lane_playlists") or {}).get(ln) or (chan.get("series_playlists") or {}).get(ep.get("series"))
    if series_pl:
        label = {"bhoot": "সব ভূতের গল্প", "food": "বাঙালির খাবারের ইতিহাসের সব গল্প"}.get(ln, "বাংলার ইতিহাসের সব গল্প")
        lines.append(f"▶ {label} এক প্লেলিস্টে: https://www.youtube.com/playlist?list={series_pl}")
    if chan.get("playlist_id"):
        lines.append(f"▶ সব গল্প এক প্লেলিস্টে: https://www.youtube.com/playlist?list={chan['playlist_id']}")
    return ("আরও গল্প:\n" + "\n".join(lines)) if lines else ""


def teaser(ep, phrases, scenes, spec, out: Path):
    """Vertical Short (9:16) from the episode's "short" scenes: the cold open and the first turn, ending on the
    open question, with word captions and an end card that sends viewers to the full story."""
    import re
    import numpy as np
    import soundfile as sf
    sh_ = ep.get("short") or {}
    want = sh_.get("scenes") or []
    if not want:
        return None
    segs = [st for s, st in zip(ep["scenes"], scenes) if s["id"] in want]
    y, sr = sf.read(out / "narration.wav", dtype="float32")
    shots_abs = [dict(x) for x in spec["shots"]]
    for a, b in zip(shots_abs, shots_abs[1:]):
        a["t1"] = b["t0"]
    shots_abs[-1]["t1"] = scenes[-1]["t1"]
    audio, ph, shots, cues, sfx, t = [], [], [], [], [], 0.0
    for st in segs:
        a0, a1 = st["t0"], min(st["t1"], st["speech_end"] + 0.6)
        off = t - a0
        audio.append(y[int(a0 * sr):int(a1 * sr)])
        ph += [{"t0": round(p["t0"] + off, 2), "t1": round(min(p["t1"], a1) + off, 2), "text": p["text"]}
               for p in phrases if a0 <= p["t0"] < a1]
        for x in shots_abs:
            if x["t0"] < a1 and x["t1"] > a0:
                d = {k: v for k, v in x.items() if k not in ("t1", "fade")}
                d["t0"] = round(max(x["t0"], a0) + off, 2)
                d.setdefault("img", f'{ep["img_dir"]}/{x["id"]}.jpg')
                fx, fy = d.get("focus", [0.5, 0.4])
                d["crop_fx"], d["focus"] = fx, [0.5, fy]  # pick the portrait slice of the wide picture around the face
                shots.append(d)
        cues += [{**c, "t0": round(max(c["t0"], a0) + off, 2), "t1": round(min(c["t1"], a1) + off, 2)}
                 for c in spec["cues"] if c["t0"] < a1 and c["t1"] > a0]
        sfx += [{**f, "t": round(f["t"] + off, 2)} for f in spec.get("sfx", []) if not f.get("bed") and a0 <= f["t"] < a1]
        sfx += [{**f, "t": round(max(f["t"], a0) + off, 2), "dur": round(min(f["t"] + f["dur"], a1 + 0.4) - max(f["t"], a0), 2)}
                for f in spec.get("sfx", []) if f.get("bed") and min(f["t"] + f["dur"] - 1.2, a1) - max(f["t"], a0) >= 2.0]
        t += a1 - a0
    tail = 3.2
    cues[-1]["t1"] = t + tail
    sf.write(out / "short_narration.wav", np.concatenate(audio), sr)
    title = re.sub(r"[^\u0980-\u09FF\s,.!?…'’-]", "", sh_["title"]).strip()  # the caption font has no emoji
    s_spec = {"score": "cues", "cues": cues, "sfx": sfx, "seed": ep.get("seed", 3), "rotation": spec.get("rotation"), "score_gain": spec["score_gain"],
              "duck_ratio": 4, "duck_release": 600, "audio": str((out / "short_narration.wav").resolve()),
              "title": title, "phrases": ph, "shots": shots, "tail": tail, "grain": 0.0,
              "overlays": [{"text": "পুরো গল্প দেখুন\nগল্পজানলা চ্যানেলে", "t0": round(t + 0.2, 2),
                            "t1": round(t + tail, 2), "style": "endcard"}]}
    (out / "short.json").write_text(json.dumps(s_spec, ensure_ascii=False, indent=1))
    return s_spec


def metadata(ep, chapters, out: Path):
    y = ep["youtube"]

    def mmss(x):
        return f"{int(x // 60)}:{int(x % 60):02d}"
    ch = "\n".join(f"{mmss(t)} {name}" for t, name in chapters)
    sub = ("নতুন গল্প এলেই জানতে গল্পজানলা সাবস্ক্রাইব করে রাখুন 🔔 "
           "https://www.youtube.com/@golpojanla?sub_confirmation=1")
    desc = y["description"].replace("CHAPTERS", "অধ্যায়:\n" + ch).replace("SUBSCRIBE", sub)
    if "RELATED" in desc:
        desc = desc.replace("RELATED", related(ep))
    import seo  # keyword first, hashtags, tags within YouTube's limit (seo.py)
    chan = json.loads((ROOT / "tools/longform/channel.json").read_text())
    desc, tags, _ = seo.fix(ep, desc, y["tags"], chan, set())
    meta = {"title": y["title"], "description": desc, "tags": tags}
    if y.get("comment"):
        meta["comment"] = y["comment"]
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    return meta


def main():
    ep_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    ep = json.loads(ep_path.read_text())
    vj = out / "voiced.json"
    voiced = json.loads(vj.read_text()) if vj.exists() else None
    if voiced and voiced.get("tts_engine") != "eleven" and not os.environ.get("TTS_ENGINES"):
        print(f"  cached narration was voiced with {voiced.get('tts_engine')}: re-voicing with ElevenLabs", flush=True)
        voiced = None  # a saved Maya voicing must never ship again (owner, 24 Dec 2026)
    if voiced is None:
        if ep_path.stem not in greenlit() and not os.environ.get("TTS_ENGINES"):  # a voice test sets TTS_ENGINES
            raise SystemExit(f"{ep_path.stem} is not in tools/longform/greenlit.txt: no ElevenLabs credits are spent "
                             "on an episode before its deep topic and script review (owner, 24 Dec 2026)")
        if not os.environ.get("TTS_ENGINES") and ep_path.stem not in voiced_before():  # a new episode, not yet paid for
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from topic_gate import check as topic_check
            if weak := topic_check(ep_path.stem):
                raise SystemExit(f"{ep_path.stem}: the topic gate stops the voicing (owner, 26 Dec 2026):\n- " + "\n- ".join(weak))
        if not os.environ.get("TTS_ENGINES"):
            apply_voice_patches(ep_path.stem, ep, out)
            check_voice_lock(ep_path.stem, ep, missing_takes(ep, out))
        voiced = voice(ep, out)
        if not os.environ.get("TTS_ENGINES"):
            lock_voice(ep_path.stem, ep)
    if "--voice-only" in sys.argv:
        return
    phrases, scenes, total = assemble(ep, voiced, out)
    spec, chapters = plan(ep, phrases, scenes, total, out)
    srt(phrases, out / "captions.srt")
    metadata(ep, chapters, out)
    print(f"narration {total:.1f}s, {len(spec['shots'])} shots, chapters: {chapters}", flush=True)
    if ep.get("film"):  # drawn by code (film.py), not painted
        sys.path.insert(0, str(ROOT / "tools/longform"))
        import film
        if "--no-render" not in sys.argv:
            film.render(ep, spec, scenes, out)
        else:
            film.prepare(ep, scenes, spec["phrases"][-1]["t1"] + spec["tail"], out)
        return
    if "--no-render" not in sys.argv:
        sys.path.insert(0, str(ROOT / "tools/short"))
        import make_short
        make_short.main(str(out / "render.json"), str(out / "video.mp4"))
        chan = json.loads((ROOT / "tools/longform/channel.json").read_text())
        if chan.get("shorts", True) and teaser(ep, phrases, scenes, spec, out):  # Shorts off: channel.json
            subprocess.run([sys.executable, str(ROOT / "tools/short/make_short.py"), str(out / "short.json"),
                            str(out / "short.mp4")], check=True)  # own process: a clean 1080x1920 frame
            print("short.mp4 rendered", flush=True)


if __name__ == "__main__":
    main()
