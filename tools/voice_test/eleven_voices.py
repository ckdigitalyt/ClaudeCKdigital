"""Listening test for ElevenLabs Bengali voices (key: ELEVENLABS_API_KEY).

    python tools/voice_test/eleven_voices.py OUTDIR

Logs the models that list Bengali and the Bengali voices in the shared library, then voices the cold open of
স্কন্ধকাটা with the newest Bengali-capable model in up to 6 voices (native Bengali library voices first).
Writes OUTDIR/*.mp3, OUTDIR/log.txt and OUTDIR/voices.json. Uses ~2,500 of the free plan's 10,000 credits.
"""
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
TEXT = json.loads((ROOT / "tools/longform/episodes/skondhokata.json").read_text())["scenes"][0]["narration_bn"]
API = "https://api.elevenlabs.io/v1/"
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    log = []

    def say(*a):
        log.append(" ".join(str(x) for x in a))
        print(log[-1], flush=True)

    sub = requests.get(API + "user/subscription", headers=H, timeout=60)
    if sub.ok:
        s = sub.json()
        say("plan:", s.get("tier"), "credits used/limit:", s.get("character_count"), "/", s.get("character_limit"))
    models = requests.get(API + "models", headers=H, timeout=60).json()
    bn = [m for m in models if any(l.get("language_id") in ("bn", "ben") or "Bengali" in l.get("name", "")
                                   for l in m.get("languages", []))]
    for m in models:
        say("model", m["model_id"], "| bengali" if m in bn else "", "| cost x", m.get("model_rates", {}).get("character_cost_multiplier"))
    order = [m["model_id"] for m in bn]
    model = next((m for m in ("eleven_v4", "eleven_v3") if m in order), order[0] if order else "eleven_v3")
    say("using model:", model)

    lib = requests.get(API + "shared-voices", headers=H, timeout=60,
                       params={"language": "bn", "page_size": 60, "sort": "usage_character_count_1y"}).json().get("voices", [])
    (out / "voices.json").write_text(json.dumps([{k: v.get(k) for k in ("name", "gender", "age", "accent", "use_case",
                                                  "descriptive", "voice_id", "public_owner_id", "usage_character_count_1y", "preview_url")}
                                                 for v in lib], ensure_ascii=False, indent=1))
    say("bengali library voices:", len(lib))
    picks = [v for v in lib if v.get("gender") == "male" and v.get("use_case") in ("narrative_story", "narration", "characters_animation", "informative_educational")][:4]
    picks += [v for v in lib if v.get("gender") == "female"][:1]
    picks += [v for v in lib if v not in picks][: max(0, 5 - len(picks))]
    voices = []
    for v in picks:
        r = requests.post(API + f"voices/add/{v['public_owner_id']}/{v['voice_id']}", headers=H, timeout=60,
                          json={"new_name": f"bn-{v['name'][:30]}"})
        vid = r.json().get("voice_id") if r.ok else None
        say("add library voice", v["name"], v.get("gender"), v.get("accent"), v.get("use_case"), "->", "ok" if vid else r.text[:200])
        if vid:
            voices.append((v["name"], vid))
    for v in picks:  # the library's own preview clips (free to download) so the voices can be heard anyway
        if v.get("preview_url"):
            safe = "".join(c if c.isalnum() else "_" for c in v["name"])[:30]
            r = requests.get(v["preview_url"], timeout=60)
            if r.ok:
                (out / f"preview_{safe}.mp3").write_bytes(r.content)
    probe = requests.post(API + f"text-to-speech/{voices[0][1]}", headers=H, timeout=120,
                          json={"text": "পরীক্ষা।", "model_id": model}) if voices else None
    if probe is not None and probe.status_code == 402:  # free plan: library voices are not allowed over the API
        say("library voices need a paid plan: using built-in voices instead")
        voices = []
    if len(voices) < 3:  # fall back to built-in voices (v3/v4 speak Bengali with any voice)
        for v in requests.get(API + "voices", headers=H, timeout=60).json().get("voices", []):
            if v.get("category") == "premade" and len(voices) < 5:
                voices.append((v["name"], v["voice_id"]))
    for name, vid in voices[:4]:
        body = {"text": TEXT, "model_id": model, "language_code": "bn"}
        r = requests.post(API + f"text-to-speech/{vid}", headers=H, timeout=300, json=body,
                          params={"output_format": "mp3_44100_128"})
        if not r.ok and "language_code" in r.text:
            body.pop("language_code")
            r = requests.post(API + f"text-to-speech/{vid}", headers=H, timeout=300, json=body,
                              params={"output_format": "mp3_44100_128"})
        safe = "".join(c if c.isalnum() else "_" for c in name)[:30]
        if r.ok:
            (out / f"{model}_{safe}.mp3").write_bytes(r.content)
            say("voiced", name, "ok", len(r.content), "bytes")
        else:
            say("voiced", name, "FAILED", r.status_code, r.text[:300])
    sub = requests.get(API + "user/subscription", headers=H, timeout=60)
    if sub.ok:
        say("credits used after test:", sub.json().get("character_count"))
    (out / "log.txt").write_text("\n".join(log) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
