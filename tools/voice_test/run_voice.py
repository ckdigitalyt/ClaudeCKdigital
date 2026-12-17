"""Voice a saved narration with one TTS engine and write narration.mp3 + timing.json (used by
.github/workflows/maya-voice-test.yml to try Maya 2 on Modal from a GitHub runner).

    python tools/voice_test/run_voice.py tools/voice_test/run3_narration.json OUTDIR [engine]
"""
import json
import logging
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bvg.config import load_config  # noqa: E402
from bvg.tts import synthesize  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
src, out = Path(sys.argv[1]), Path(sys.argv[2])
engine = sys.argv[3] if len(sys.argv) > 3 else "maya_kaggle"
cfg = load_config(None)
cfg["tts"]["engines"] = [engine]
script = json.loads(src.read_text())
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
synthesize(script, cfg, out / "clips")
took = time.time() - t0
gap = cfg["video"]["scene_gap_seconds"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(gap),
                str(out / "gap.wav")], check=True)
lst = out / "list.txt"
lst.write_text("".join(f"file '{Path(s['audio']['wav']).resolve()}'\nfile '{(out / 'gap.wav').resolve()}'\n"
                       for s in script["scenes"]))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c:a", "libmp3lame", "-b:a", "160k", str(out / "narration.mp3")], check=True)
total = sum(s["audio"]["duration"] for s in script["scenes"]) + gap * len(script["scenes"])
(out / "timing.json").write_text(json.dumps({"engine": script.get("tts_engine"), "voice": cfg["tts"].get("maya_voice"),
                                             "seconds_to_synthesise": round(took, 1), "narration_minutes": round(total / 60, 2),
                                             "scenes": [{"id": s["id"], "duration": round(s["audio"]["duration"], 2)}
                                                        for s in script["scenes"]]}, ensure_ascii=False, indent=1))
print(f"engine={script.get('tts_engine')} narration={total / 60:.2f} min, synthesis took {took:.0f}s")
