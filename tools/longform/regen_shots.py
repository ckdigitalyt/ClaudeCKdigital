"""Repaint chosen shots of an episode outside the daily run (a fix after review).

    python tools/longform/regen_shots.py SPEC.json OUTDIR

SPEC: {"episode": "kanabhulo", "variants": 2,
       "shots": [{"id": "s10", "p": "full prompt", "refs": ["tools/longform/fixes/x/ref.jpg"], "size": [1536, 1024]}]}
Each shot is painted `variants` times (OUTDIR/<id>_1.jpg, ...) with the normal provider chain
(Cloudflare, then Pollinations, then the HF Space), so the best take can be picked by eye.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_cf as ic  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def main(spec_path: str, out: str) -> None:
    sp = json.loads(Path(spec_path).read_text())
    o = Path(out)
    o.mkdir(parents=True, exist_ok=True)
    for sh in sp["shots"]:
        for k in range(1, int(sp.get("variants", 1)) + 1):
            f = o / f"{sh['id']}_{k}.jpg"
            try:
                ic.run(sh["p"] + (f" Variation {k}." if k > 1 else ""), [ROOT / r for r in sh.get("refs", [])],
                       *sh.get("size", [1536, 1024])).save(f, quality=94)
                print("ok", f.name, flush=True)
            except Exception as e:  # noqa: BLE001
                print("FAILED", f.name, e, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
