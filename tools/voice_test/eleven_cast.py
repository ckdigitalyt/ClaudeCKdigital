"""Build the channel's ElevenLabs voice cast (key: ELEVENLABS_API_KEY).

    python tools/voice_test/eleven_cast.py OUTDIR

1. Logs the plan, credits and voice-slot limit; removes the earlier test voices (named "bn-...").
2. Lists the Bengali library voices with their locale/accent; adds the chosen West Bengal (bn-IN) voices.
3. Designs the roles the library lacks (Voice Design), 3 previews each; the first becomes the cast voice,
   all previews are saved for listening.
Writes OUTDIR/cast.json (role -> voice_id, name, source), OUTDIR/library_bn.json, OUTDIR/*.mp3, OUTDIR/log.txt.
"""
import base64
import json
import os
import sys
from pathlib import Path

import requests

API = "https://api.elevenlabs.io/v1/"
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}

# role -> library voice name prefix (West Bengal voices, chosen by ear from previews / names)
LIBRARY = {"NARRATOR": "Subhajit - Grounded", "MOTHER": "Madhusmita", "TEEN_GIRL": "Swati S - Young Sweet",
           "YOUNG_WOMAN": "Girija", "YOUNG_MAN": "Dipankar"}
SAMPLE = {
    "GRANDMOTHER": "ওরে বুলু, শোন। সন্ধে নামলে বটতলার দিকে তাকাবি না। আমার ঠাকুমা বলতেন, ওখানে কানাভুলো থাকে। "
                   "চেনা পথকে অচেনা করে দেয়। যা বলছি মন দিয়ে শোন, বাবা।",
    "GRANDFATHER": "সে অনেক কাল আগের কথা রে। তখন এ গ্রামে না ছিলো আলো, না ছিলো পাকা রাস্তা। "
                   "হাট থেকে ফিরতে রাত হলে সবাই দল বেঁধে ফিরতো। একা ফেরার সাহস কারও ছিলো না।",
    "FATHER": "মিনু, বুলুর হাত ছাড়বি না। আমি লণ্ঠনটা নিয়ে আসছি। ভয় কী? এই তো আমি আছি। "
              "সারারাত তোদের খুঁজেছি, গোটা গ্রাম খুঁজেছে। চল, সবাই মিলে বাড়ি ফিরি। মা খুব কাঁদছে রে।",
    "BOY": "দিদি, দিদি! আমরা বোধহয় ঘুরে গেছি। ওই দ্যাখো, আবার সেই বটগাছ! আমার খুব ভয় করছে। "
           "পা দুটো আর চলছে না দিদি। চলো না, বাড়ি যাই। দিদার কাছে যাবো, এক্ষুনি যাবো।",
    "GHOST": "ঘুরে দাঁড়াস না… আমার পিছু পিছু আয়… পথ আমি চিনি… অনেক বছর ধরে চিনি… "
             "এই মাঠ, এই বটগাছ, এই কুয়াশা… সব আমার… আয়… আর একটু… আর একটু কাছে আয়…",
}
DESIGN = {
    "GRANDMOTHER": "A 75-year-old Bengali grandmother from a village near Kolkata, West Bengal. Soft, slightly hoarse, "
                   "warm and loving but firm when she warns. Slow, natural Kolkata Bengali (Indian Bengali) accent, "
                   "not Bangladeshi. Close, intimate, clean studio recording.",
    "GRANDFATHER": "A 72-year-old Bengali grandfather from rural West Bengal, India. Deep, slow, gravelly, gentle "
                   "storyteller voice with natural pauses. Kolkata (Indian) Bengali accent, not Bangladeshi. "
                   "Clean studio recording.",
    "FATHER": "A 40-year-old Bengali father from West Bengal, India. Warm, steady, reassuring baritone, natural "
              "conversational Kolkata Bengali accent, not Bangladeshi. Clean studio recording.",
    "BOY": "A young Bengali boy's voice, bright, light and high-pitched, innocent and a little scared, speaking natural "
           "Kolkata (West Bengal, India) Bengali, not Bangladeshi. Clean studio recording.",
    "GHOST": "An eerie, ancient ghost speaking Bengali in a low, breathy, slow whisper with a slightly nasal tone, "
             "cold and hollow, as in old Bengali ghost tales. Kolkata Bengali accent. Clean recording, no music.",
}


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    log = []

    def say(*a):
        log.append(" ".join(str(x) for x in a))
        print(log[-1], flush=True)

    s = requests.get(API + "user/subscription", headers=H, timeout=60).json()
    say("plan:", s.get("tier"), "| credits:", s.get("character_count"), "/", s.get("character_limit"),
        "| voice slots:", s.get("voice_slots_used"), "/", s.get("voice_limit"),
        "| can design/clone:", s.get("can_use_instant_voice_cloning"))
    mine = requests.get(API + "voices", headers=H, timeout=60).json().get("voices", [])
    for v in mine:
        if v.get("name", "").startswith("bn-"):
            r = requests.delete(API + f"voices/{v['voice_id']}", headers=H, timeout=60)
            say("removed old voice", v["name"], r.status_code)

    lib, page = [], 0
    while page < 4:
        r = requests.get(API + "shared-voices", headers=H, timeout=60,
                         params={"language": "bn", "page_size": 100, "page": page}).json()
        lib += r.get("voices", [])
        if not r.get("has_more"):
            break
        page += 1
    keep = ("name", "gender", "age", "accent", "locale", "use_case", "descriptive", "voice_id", "public_owner_id",
            "verified_languages", "preview_url", "usage_character_count_1y")
    (out / "library_bn.json").write_text(json.dumps([{k: v.get(k) for k in keep} for v in lib], ensure_ascii=False, indent=1))
    say("bengali library voices:", len(lib))

    have = {v["name"][5:]: v["voice_id"] for v in mine if v.get("name", "").startswith("cast-")}
    cast = {}
    for role, prefix in LIBRARY.items():
        if role in have:
            cast[role] = {"voice_id": have[role], "name": prefix, "source": "library"}
            continue
        v = next((x for x in sorted(lib, key=lambda x: -(x.get("usage_character_count_1y") or 0))
                  if x["name"].startswith(prefix)), None)
        if not v:
            say("library voice not found:", role, prefix)
            continue
        locs = [l.get("locale") or l.get("accent") for l in (v.get("verified_languages") or [])]
        r = requests.post(API + f"voices/add/{v['public_owner_id']}/{v['voice_id']}", headers=H, timeout=60,
                          json={"new_name": f"cast-{role}"})
        vid = r.json().get("voice_id") if r.ok else None
        say("library", role, "=", v["name"], "| locale", v.get("locale"), locs, "->", vid or r.text[:200])
        if vid:
            cast[role] = {"voice_id": vid, "name": v["name"], "source": "library"}
            if v.get("preview_url"):
                (out / f"{role}_library_preview.mp3").write_bytes(requests.get(v["preview_url"], timeout=60).content)

    for role, desc in DESIGN.items():
        if role in have:
            cast[role] = {"voice_id": have[role], "name": f"designed {role.lower()}", "source": "design"}
            continue
        body = {"voice_description": desc, "text": SAMPLE[role], "model_id": "eleven_ttv_v3"}
        r = requests.post(API + "text-to-voice/design", headers=H, json=body, timeout=300)
        if r.status_code in (404, 405, 422):
            body = {"voice_description": desc, "text": SAMPLE[role]}
            r = requests.post(API + "text-to-voice/create-previews", headers=H, json=body, timeout=300)
        if not r.ok:
            say("design FAILED", role, r.status_code, r.text[:400])
            continue
        prev = r.json().get("previews", [])
        for i, p in enumerate(prev):
            (out / f"{role}_design_{i + 1}.mp3").write_bytes(base64.b64decode(p["audio_base_64"]))
        if not prev:
            say("design returned no previews", role)
            continue
        c = requests.post(API + "text-to-voice", headers=H, timeout=120,
                          json={"voice_name": f"cast-{role}", "voice_description": desc,
                                "generated_voice_id": prev[0]["generated_voice_id"]})
        if c.status_code in (404, 405):
            c = requests.post(API + "text-to-voice/create-voice-from-preview", headers=H, timeout=120,
                              json={"voice_name": f"cast-{role}", "voice_description": desc,
                                    "generated_voice_id": prev[0]["generated_voice_id"]})
        vid = c.json().get("voice_id") if c.ok else None
        say("designed", role, len(prev), "previews ->", vid or c.text[:300])
        if vid:
            cast[role] = {"voice_id": vid, "name": f"designed {role.lower()}", "source": "design",
                          "previews": [p["generated_voice_id"] for p in prev]}
    (out / "cast.json").write_text(json.dumps(cast, ensure_ascii=False, indent=1))
    s = requests.get(API + "user/subscription", headers=H, timeout=60).json()
    say("after: credits", s.get("character_count"), "/", s.get("character_limit"), "| slots",
        s.get("voice_slots_used"), "/", s.get("voice_limit"))
    (out / "log.txt").write_text("\n".join(log) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
