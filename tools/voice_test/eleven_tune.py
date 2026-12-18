"""Voice tuning test: narrator settings vs the library preview, and candidate voices for the child roles.

    python tools/voice_test/eleven_tune.py OUT
Library candidates are added to the account only for the test and removed again (voice slots).
"""
import base64
import json
import os
import sys
from pathlib import Path

import requests

API = "https://api.elevenlabs.io/v1/"
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
CAST = json.loads((Path(__file__).resolve().parents[2] / "tools/longform/cast.json").read_text())
log = []

NARR = ("কুড়ি মিনিটের পথ। সারা জীবনে কতবার হেঁটেছে ওরা। কিন্তু সেই রাতে, ধানকাটা মাঠের মাঝখানে, মিনু আর বুলু "
        "চারবার ফিরে এলো একই বটগাছের নিচে। চারবার। আর যে লোকটা লণ্ঠন হাতে ওদের আগে আগে হাঁটছিলো, সে কে?")
MINU = "ভয় কী? কুড়ি মিনিটের তো পথ। আলের ওপর দিয়ে সোজা গেলেই বাড়ি। আমার নাম মিনু। বাবার নাম হরিপদ ঘোষ। আমাদের গ্রাম কেশবপুর।"
BULU = "দিদি, আমরা বোধহয় ঘুরে গেছি। আমার খুব ভয় করছে। আমার নাম বুলু। বাবার নাম হরিপদ ঘোষ। গ্রাম কেশবপুর।"
NARR_SETTINGS = {
    "n_current": ("eleven_v4", {"stability": 0.5, "similarity_boost": 0.75, "speed": 0.9}),
    "n_v4_speed100_sim90": ("eleven_v4", {"stability": 0.5, "similarity_boost": 0.9, "speed": 1.0, "use_speaker_boost": True}),
    "n_v4_speed95_stab70": ("eleven_v4", {"stability": 0.7, "similarity_boost": 0.9, "speed": 0.95, "use_speaker_boost": True}),
    "n_v3_speed100": ("eleven_v3", {"stability": 0.5, "similarity_boost": 0.9, "speed": 1.0}),
}
MINU_CAND = ["Swati S - Young Sweet", "Niharika - Sweet", "Mahika M", "Snigdha", "Bhumi G", "Parnita"]
BULU_CAND = ["Indrani K", "Alisha", "Niharika - Energetic", "Tarini", "Palak M", "Rimjhim - Upbeat"]


def say(*a):
    print(*a, flush=True)
    log.append(" ".join(str(x) for x in a))


def tts(vid, text, out: Path, model="eleven_v4", vs=None):
    body = {"text": text, "model_id": model, "language_code": "bn",
            "voice_settings": vs or {"stability": 0.5, "similarity_boost": 0.8, "speed": 0.95}}
    r = requests.post(API + f"text-to-speech/{vid}", headers=H, json=body, timeout=300,
                      params={"output_format": "mp3_44100_128"})
    if not r.ok and "language_code" in r.text:
        body.pop("language_code")
        r = requests.post(API + f"text-to-speech/{vid}", headers=H, json=body, timeout=300,
                          params={"output_format": "mp3_44100_128"})
    if r.ok:
        out.write_bytes(r.content)
    say(out.name, r.status_code, "" if r.ok else r.text[:200])
    return r.ok


def library():
    lib = []
    for page in range(4):
        r = requests.get(API + "shared-voices", headers=H, timeout=60,
                         params={"language": "bn", "page_size": 100, "page": page}).json()
        lib += r.get("voices", [])
        if not r.get("has_more"):
            break
    return lib


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    lib = library()
    find = lambda p: next((v for v in lib if v["name"].startswith(p)), None)
    sub = find("Subhajit - Grounded")
    if sub and sub.get("preview_url"):
        (out / "n_library_preview.mp3").write_bytes(requests.get(sub["preview_url"], timeout=60).content)
    for name, (model, vs) in NARR_SETTINGS.items():
        tts(CAST["NARRATOR"]["voice_id"], NARR, out / f"{name}.mp3", model, vs)
    # emotion tags on the current boy voice (do v4 tags act, or get read aloud?)
    for tag in ("", "[scared] ", "[crying] "):
        tts(CAST["BOY"]["voice_id"], tag + BULU, out / f"bulu_current_tag{tag.strip('[] ') or 'none'}.mp3")
    for role, text, cands in (("minu", MINU, MINU_CAND), ("bulu", BULU, BULU_CAND)):
        for p in cands:
            v = find(p)
            if not v:
                say("not found", p)
                continue
            safe = "".join(c if c.isalnum() else "_" for c in v["name"])[:28]
            mine = next((c["voice_id"] for c in CAST.values() if c.get("name", "").startswith(p)), None)
            vid, temp = mine, False
            if not vid:
                r = requests.post(API + f"voices/add/{v['public_owner_id']}/{v['voice_id']}", headers=H, timeout=60,
                                  json={"new_name": f"tmp-{safe}"})
                vid, temp = (r.json().get("voice_id"), True) if r.ok else (None, False)
                if not vid:
                    say("add failed", p, r.status_code, r.text[:200])
                    continue
            tts(vid, text, out / f"{role}_{safe}.mp3")
            if temp:
                requests.delete(API + f"voices/{vid}", headers=H, timeout=60)
    # a designed 18-year-old for Minu (adult voice; child-voice design is blocked by ElevenLabs)
    body = {"voice_description": "An 18-year-old Bengali girl from a village near Kolkata, light, clear, youthful and "
            "bright voice, earnest and brave but a little nervous, natural West Bengal Bengali accent, not Bangladeshi. "
            "Clean studio recording.", "model_id": "eleven_ttv_v3", "text": MINU + " চল বুলু, হাতটা শক্ত করে ধর।", "guidance_scale": 5}
    r = requests.post(API + "text-to-voice/design", headers=H, json=body, timeout=300)
    ids = {}
    if r.ok:
        for j, p in enumerate(r.json().get("previews", []), 1):
            (out / f"minu_design_{j}.mp3").write_bytes(base64.b64decode(p["audio_base_64"]))
            ids[f"minu_design_{j}"] = p["generated_voice_id"]
    else:
        say("design minu FAILED", r.status_code, r.text[:200])
    (out / "design_ids.json").write_text(json.dumps(ids, indent=1))
    (out / "log.txt").write_text("\n".join(log) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
