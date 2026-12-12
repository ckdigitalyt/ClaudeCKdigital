"""Maya 2 Native (maya-research/maya2-native, Apache-2.0) on a Modal GPU.

Deploy once (and after changing this file):
    MODAL_TOKEN_ID=... MODAL_TOKEN_SECRET=... modal deploy bvg/modal_maya.py

The pipeline (bvg/tts.py, engine "maya_modal") sends every sentence of a video in one call and gets
16-bit 24 kHz PCM back. Modal's free Starter plan includes monthly credit; a 10-minute video uses a few
GPU-minutes on an L4.
"""
from __future__ import annotations

import modal

APP_NAME = "bvg-maya-tts"
MAYA_COMMIT = "c6b376868e268551d065c4206193e96257bef4a1"  # pinned: github.com/MayaResearch/maya2-native

app = modal.App(APP_NAME)
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "libsndfile1")
    .pip_install(f"maya3 @ git+https://github.com/MayaResearch/maya2-native@{MAYA_COMMIT}",
                 extra_index_url="https://download.pytorch.org/whl/cu128")
    .env({"HF_HOME": "/cache/hf"})
)
cache = modal.Volume.from_name("bvg-maya-cache", create_if_missing=True)


@app.cls(gpu="L4", image=image, volumes={"/cache": cache}, timeout=3600, scaledown_window=60, max_containers=1)
class Maya:
    @modal.enter()
    def load(self):
        from maya3 import Maya3TTS

        self.tts = Maya3TTS.from_pretrained("maya-research/maya2-native", max_seats=8)
        cache.commit()

    @modal.method()
    def synth(self, texts: list[str], voice: str = "Siddhant", lang: str = "bn", seed: int = 7) -> list[bytes]:
        """Each text -> int16 mono PCM at 24 kHz (empty bytes if generation failed)."""
        from concurrent.futures import ThreadPoolExecutor

        import numpy as np

        def one(args):
            i, t = args
            try:
                w = self.tts.generate(t, lang=lang, voice=voice, normalize=True, seed=seed + i)
                return (np.clip(w, -1, 1) * 32767).astype(np.int16).tobytes()
            except Exception as e:  # noqa: BLE001
                print("generation failed:", i, e)
                return b""

        with ThreadPoolExecutor(8) as ex:  # concurrent calls are batched on the GPU by the engine
            return list(ex.map(one, enumerate(texts)))
