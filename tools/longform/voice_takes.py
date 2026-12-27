"""Voice an episode through the ElevenLabs connector (half price until 31 Dec 2026) instead of the API.

    python tools/longform/voice_takes.py list EPISODE            the lines still to record, as JSON (no credits)
    python tools/longform/voice_takes.py save EPISODE KEY URL    keep one recording in voice_takes/EPISODE/KEY.mp3

Record each line with creative_generate_speech: generations_count 1, the voice, model and settings given here.
Then run voice-episode.yml: bvg/tts.py uses these recordings and buys only the lines that have none.
"""
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools/longform")]
import build_episode as be  # noqa: E402
from bvg import tts  # noqa: E402
from bvg.config import load_config  # noqa: E402


def lines(ep: dict) -> list[dict]:
    cfg = load_config(None)
    cfg["_voice_cast"] = ep.get("voice_cast", {})
    t, cast, out = cfg["tts"].get("eleven", {}), tts._eleven_cast(), {}
    model = t.get("model", "eleven_v4")
    for sc in ep["scenes"]:
        for _, phrases, (role, tone) in tts._scene_units(sc, "eleven", cfg):
            role = role if role in cast else "NARRATOR"
            narr = role == "NARRATOR"
            for ph in phrases:
                text = f"[{tone}] {ph}" if tone in tts.TONES else ph
                key = tts.take_key(cast[role], model, text)
                out[key] = {"key": key, "scene": sc["id"], "role": role, "voice_id": cast[role], "model_id": model, "text": text,
                            "voice_settings": {"stability": t.get("narrator_stability" if narr else "stability", .7 if narr else .5),
                                               "similarity": t.get("narrator_similarity" if narr else "similarity", .9 if narr else .8)}}
    return list(out.values())


def refuse(name: str) -> str | None:
    """The same gates as the paid workflow: reviewed script, good topic, never bought twice."""
    from topic_gate import check
    if name in be.voiced_before():
        return f"{name} is already voiced: its script is final"
    if name not in be.greenlit():
        return f"{name} is not in greenlit.txt: review the script first"
    weak = check(name)
    return "the topic gate stops the voicing: " + "; ".join(weak) if weak else None


def main():
    cmd, name = sys.argv[1:3]
    ep = json.loads((ROOT / f"tools/longform/episodes/{name}.json").read_text())
    if why := refuse(name):
        raise SystemExit(why)
    todo, folder = lines(ep), tts._TAKES / name
    if cmd == "list":
        left = [x for x in todo if not (folder / f"{x['key']}.mp3").exists()]
        print(json.dumps(left, ensure_ascii=False, indent=1))
        print(f"{len(left)} of {len(todo)} lines to record, {sum(len(x['text']) for x in left)} characters", file=sys.stderr)
        return
    key, url = sys.argv[3:5]
    if key not in {x["key"] for x in todo}:
        raise SystemExit(f"{key} is not a line of {name}")
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / f"{key}.mp3"
    f.write_bytes(urllib.request.urlopen(url, timeout=60).read())
    sec = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                         capture_output=True, text=True).stdout.strip()
    if not sec:
        f.unlink()
        raise SystemExit("not an audio file")
    print(f.name, sec, "s")


if __name__ == "__main__":
    main()
