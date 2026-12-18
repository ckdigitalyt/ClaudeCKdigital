"""Voice one passage with several Gemini TTS voices for a side-by-side listening test.

    GEMINI_TTS_API_KEY=... python tools/voice_test/gemini_voices.py OUTDIR

Writes OUTDIR/<model>_<voice>.mp3 and OUTDIR/log.txt. The passage is the cold open of স্কন্ধকাটা, so it can be
compared with the channel's current narration of the same words.
"""
import base64
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
EP = json.loads((ROOT / "tools/longform/episodes/skondhokata.json").read_text())
TEXT = EP["scenes"][0]["narration_bn"]
STYLE = ("Read this Bengali ghost story aloud like a skilled radio storyteller from Kolkata: warm, low and intimate, "
         "unhurried, with natural pauses and quiet suspense, standard Kolkata Bengali pronunciation")
VOICES = ["Charon", "Orus", "Algenib", "Iapetus", "Sadachbia", "Kore"]
MODELS = ["gemini-2.5-flash-preview-tts", "gemini-2.5-pro-preview-tts"]


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    key = os.environ["GEMINI_TTS_API_KEY"]
    log = []
    for model in MODELS:
        for voice in VOICES if model.startswith("gemini-2.5-flash") else VOICES[:2]:
            body = {"contents": [{"parts": [{"text": f"{STYLE}:\n\n{TEXT}"}]}],
                    "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                        "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
            for attempt in range(4):
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                  headers={"x-goog-api-key": key}, json=body, timeout=300)
                if r.status_code in (429, 500, 503):
                    time.sleep(25 * (attempt + 1))
                    continue
                break
            if r.status_code != 200:
                log.append(f"{model} {voice}: HTTP {r.status_code} {r.text[:300]}")
                print(log[-1], flush=True)
                continue
            part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
            pcm = out / f"{model}_{voice}.pcm"
            pcm.write_bytes(base64.b64decode(part["data"]))
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(pcm),
                            "-af", "loudnorm=I=-16", "-b:a", "128k", str(out / f"{model.split('-preview')[0]}_{voice}.mp3")],
                           check=True)
            pcm.unlink()
            log.append(f"{model} {voice}: ok")
            print(log[-1], flush=True)
            time.sleep(8)
    (out / "log.txt").write_text("\n".join(log) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
