"""Buy a few takes of a few words in the narrator's voice (env TEXTS "a||b", TAKES). At most 600 characters in all.

The chosen take is spliced into the old scene recording by hand, and the finished scene is saved as
tools/longform/voice_patch/<episode>/<scene id>.wav: build_episode.apply_voice_patches puts it over the cached take.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bvg.config import load_config  # noqa: E402
from bvg.tts import _to_float, _write_wav, e_eleven, normalise_for_tts  # noqa: E402

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    texts = [t.strip() for t in os.environ["TEXTS"].split("||") if t.strip()]
    n = min(int(os.environ.get("TAKES") or 3), 4)
    if sum(map(len, texts)) * n > 600:
        raise SystemExit("more than 600 characters: this tool is for a few seconds only")
    cfg = load_config(None)
    for i, t in enumerate(texts):
        for k in range(n):
            f = out / f"v{i}_t{k}.wav"
            e_eleven(normalise_for_tts(t), cfg, f, role="NARRATOR")
            _write_wav(f, _to_float(f))
            print(f.name, t)
