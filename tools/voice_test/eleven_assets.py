"""ElevenLabs assets: music + sound library (assets/eleven/library.json) and voice re-designs.

    python tools/voice_test/eleven_assets.py library OUT        # generate every missing file in the library
    python tools/voice_test/eleven_assets.py design ROLE OUT     # 2 prompts x 3 previews for ROLE (not saved)
    python tools/voice_test/eleven_assets.py save ROLE GEN_ID    # save a preview as the cast voice for ROLE
Existing files in assets/eleven/ are never regenerated (credits).
"""
import base64
import json
import os
import sys
from pathlib import Path

import requests

API = "https://api.elevenlabs.io/v1/"
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "assets" / "eleven"
CAST = ROOT / "tools" / "longform" / "cast.json"
log = []


def say(*a):
    print(*a, flush=True)
    log.append(" ".join(str(x) for x in a))


def library(out: Path):
    spec = json.loads((LIB / "library.json").read_text())
    (out / "music").mkdir(parents=True, exist_ok=True)
    (out / "sfx").mkdir(parents=True, exist_ok=True)
    for name, prompt in spec["music"].items():
        if (LIB / "music" / f"{name}.mp3").exists():
            continue
        secs = spec.get("music_lengths", {}).get(name, spec["music_seconds"])  # longer tracks for the main moods
        body = {"prompt": prompt, "music_length_ms": int(secs * 1000), "model_id": "music_v1",
                "force_instrumental": True}
        r = requests.post(API + "music", headers=H, json=body, timeout=600, params={"output_format": "mp3_44100_128"})
        if not r.ok and "force_instrumental" in r.text:
            body.pop("force_instrumental")
            r = requests.post(API + "music", headers=H, json=body, timeout=600, params={"output_format": "mp3_44100_128"})
        if r.ok and len(r.content) > 20000:
            (out / "music" / f"{name}.mp3").write_bytes(r.content)
            say("music", name, "ok", len(r.content))
        else:
            say("music", name, "FAILED", r.status_code, r.text[:300])
    for name, (text, dur, loop) in spec["sfx"].items():
        if (LIB / "sfx" / f"{name}.mp3").exists():
            continue
        r = None
        for model in ("eleven_text_to_sound_v3", "eleven_text_to_sound_v2"):
            body = {"text": text, "duration_seconds": dur, "prompt_influence": 0.5, "model_id": model}
            if loop:
                body["loop"] = True
            r = requests.post(API + "sound-generation", headers=H, json=body, timeout=300,
                              params={"output_format": "mp3_44100_128"})
            if r.ok:
                break
            say("sfx", name, model, r.status_code, r.text[:200])
        if r is not None and r.ok:
            (out / "sfx" / f"{name}.mp3").write_bytes(r.content)
            say("sfx", name, "ok", len(r.content))


DESIGN = {"ELDER_WOMAN": [  # second try, 20 Dec 2026: the owner rejected the first set as very bad
    "A real Bengali thakuma of sixty from an old north Kolkata family, speaking natural everyday West Bengal Bengali "
    "with a soft Kolkata lilt. Warm, round, motherly alto voice, gently aged with a light natural rasp, calm and "
    "affectionate, smiling while she talks, unhurried. Natural and human, not robotic, not theatrical, not frail. "
    "Close-mic studio recording, no music.",
    "A sixty-year-old Bengali grandmother from Kolkata, India, a retired schoolteacher's wife: clear, sweet, mature "
    "female voice with a little age in it, soft and kind, a hint of playful teasing, speaking colloquial Kolkata "
    "Bengali like a grandmother talking to her grandson after lunch. Natural conversational delivery. Clean recording.",
    "An older Bengali woman of about sixty from West Bengal, low and warm voice, slightly husky from years of talking, "
    "relaxed and loving, gentle laugh in her voice, authentic Kolkata Bengali pronunciation, not Bangladeshi, not "
    "Hindi-accented. Intimate storytelling tone, natural breathing, studio quality."],
    "GRANDMOTHER": [
    "A very old Bengali grandmother, about eighty years old, frail and thin voice with a gentle age tremble, slightly "
    "hoarse and crackly, slow and soft-spoken, warm but tired, speaking Kolkata (West Bengal, India) Bengali. "
    "Clearly elderly, not middle-aged. Clean studio recording.",
    "An elderly village widow from West Bengal in her late seventies, low, husky, breathy old-woman voice, a little "
    "shaky, unhurried, telling old stories at night, Kolkata Bengali accent, not Bangladeshi. Clean recording, no music."]}
SAMPLE = {"ELDER_WOMAN": "ওমা, এইটুকু ছেলে, পান সাজবে? আয়, আমার কাছে বোস। আগে পাতাটা ভালো করে মুছে নে, "
                         "তারপর একটুখানি চুন, বেশি দিলে কিন্তু জিভ পুড়ে যাবে। হ্যাঁ, এইবার খয়ের। বাঃ, বেশ হয়েছে তো! "
                         "যা তো, নজর লাগাস না।",
          "GRANDMOTHER": "ফিরবি পাড়ার লোকের সঙ্গে, দল বেঁধে। একা একা ফিরবি না। আর মাঠের মাঝখানে যে বুড়ো বটগাছটা, "
                         "রাতে তার দিকে তাকাবি না। ওখানে কানাভুলো থাকে। শুনছিস তো, মিনু? আমার কথাটা মনে রাখিস।"}


def design(role: str, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    ids = {}
    for k, desc in enumerate(DESIGN[role], 1):
        body = {"voice_description": desc, "model_id": "eleven_ttv_v3", "text": SAMPLE[role], "guidance_scale": 3 if role == "ELDER_WOMAN" else 5}
        r = requests.post(API + "text-to-voice/design", headers=H, json=body, timeout=300)
        if not r.ok:
            say("design", role, k, "FAILED", r.status_code, r.text[:300])
            continue
        for j, p in enumerate(r.json().get("previews", []), 1):
            f = out / f"{role}_v{k}_{j}.mp3"
            f.write_bytes(base64.b64decode(p["audio_base_64"]))
            ids[f.stem] = p["generated_voice_id"]
            say("preview", f.name, p["generated_voice_id"])
    (out / f"{role}_previews.json").write_text(json.dumps(ids, indent=1))


DESC = {"TEEN_GIRL": "A young Bengali girl's light, clear, youthful voice, earnest and brave, West Bengal Bengali accent."}


def save(role: str, gen_id: str):
    cast = json.loads(CAST.read_text())
    old = cast.get(role, {}).get("voice_id")
    r = requests.post(API + "text-to-voice", headers=H, timeout=120,
                      json={"voice_name": f"cast-{role}", "voice_description": DESIGN.get(role, [DESC.get(role, f"Bengali story character voice: {role.lower()}, Kolkata accent")])[0][:900],
                            "generated_voice_id": gen_id})
    if not r.ok:
        say("save FAILED", r.status_code, r.text[:300])
        return
    if old:
        say("removed old", role, requests.delete(API + f"voices/{old}", headers=H, timeout=60).status_code)
    cast[role] = {**{k: v for k, v in cast.get(role, {}).items() if k == "fx"},
                  "voice_id": r.json()["voice_id"], "name": f"designed {role.lower()}", "source": "design"}
    CAST.write_text(json.dumps(cast, ensure_ascii=False, indent=1) + "\n")
    say("saved", role, cast[role]["voice_id"])


def addlib(role: str, prefix: str):
    """Make a library voice (name prefix) the cast voice for ROLE, removing the role's previous voice."""
    cast = json.loads(CAST.read_text())
    lib = []
    for page in range(4):
        r = requests.get(API + "shared-voices", headers=H, timeout=60,
                         params={"language": "bn", "page_size": 100, "page": page}).json()
        lib += r.get("voices", [])
        if not r.get("has_more"):
            break
    v = next((x for x in lib if x["name"].startswith(prefix)), None)
    if not v:
        say("library voice not found:", prefix)
        return
    old = cast.get(role, {}).get("voice_id")
    if old:
        say("removed old", role, requests.delete(API + f"voices/{old}", headers=H, timeout=60).status_code)
    r = requests.post(API + f"voices/add/{v['public_owner_id']}/{v['voice_id']}", headers=H, timeout=60,
                      json={"new_name": f"cast-{role}"})
    if not r.ok:
        say("add FAILED", r.status_code, r.text[:300])
        return
    cast[role] = {"voice_id": r.json()["voice_id"], "name": v["name"], "source": "library"}
    CAST.write_text(json.dumps(cast, ensure_ascii=False, indent=1) + "\n")
    say("saved", role, v["name"], cast[role]["voice_id"])


if __name__ == "__main__":
    mode = sys.argv[1]
    out = Path(sys.argv[-1])
    if mode == "library":
        library(out)
    elif mode == "design":
        design(sys.argv[2], out)
    elif mode == "save":
        save(sys.argv[2], sys.argv[3])
        out = Path("/tmp/pub/assets")
    elif mode == "addlib":
        addlib(sys.argv[2], sys.argv[3])
        out = Path("/tmp/pub/assets")
        out = Path("/tmp/pub/assets")
    out.mkdir(parents=True, exist_ok=True)
    (out / "log.txt").write_text("\n".join(log) + "\n")
