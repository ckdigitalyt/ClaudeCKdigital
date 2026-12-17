"""Maya 2 Native narration on a free Kaggle GPU (no credit card; a phone-verified Kaggle account).

Every sentence of a video goes into ONE private Kaggle script run (bvg/maya_kaggle_kernel.py): push,
wait for it to finish (model install + load take a few minutes), download maya_result.npz.

Auth: KAGGLE_API_TOKEN (Kaggle > Settings > API > Generate New Token), or the legacy pair
KAGGLE_USERNAME + KAGGLE_KEY. Weekly free GPU quota is about 30 hours; one video uses well under one.
"""
from __future__ import annotations

import base64
import io
import json
import logging
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np

log = logging.getLogger("bvg.maya_kaggle")
KERNEL = Path(__file__).with_name("maya_kaggle_kernel.py")


class KaggleUnavailable(RuntimeError):
    pass


def _kaggle(*args, timeout=600) -> str:
    p = subprocess.run(["kaggle", *args], capture_output=True, text=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"kaggle {' '.join(args[:2])} failed: {(p.stdout + p.stderr)[-1500:]}")
    return p.stdout


def _username() -> str:
    if os.environ.get("KAGGLE_USERNAME"):
        return os.environ["KAGGLE_USERNAME"]
    from kaggle.api.kaggle_api_extended import KaggleApi  # token-only auth: ask Kaggle who we are

    api = KaggleApi()
    api.authenticate()
    return api.config_values["username"]


def build_kernel(job: dict) -> str:
    tpl = KERNEL.read_text()
    with_job = tpl.replace('JOB = "__JOB__"', 'JOB = "%s"' % base64.b64encode(json.dumps(job).encode()).decode(), 1)
    return with_job.replace('SRC = "__SRC__"', 'SRC = "%s"' % base64.b64encode(with_job.encode()).decode(), 1)


def synth(texts: list[str], voice: str = "Siddhant", seed: int = 7, takes: int = 2, slug: str = "bvg-maya-tts",
          wait_minutes: int = 180, keep_dir: Path | None = None) -> dict[str, list[bytes]]:
    """texts -> {text: [int16 PCM @ 24 kHz per take]}."""
    if not (os.environ.get("KAGGLE_API_TOKEN") or (os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"))):
        raise KaggleUnavailable("KAGGLE_API_TOKEN (or KAGGLE_USERNAME + KAGGLE_KEY) not set")
    try:
        import kaggle  # noqa: F401
    except ImportError as e:
        raise KaggleUnavailable("kaggle package not installed") from e
    except Exception as e:  # noqa: BLE001  (the package authenticates on import)
        raise KaggleUnavailable(f"kaggle authentication failed: {e}") from e
    user = _username()
    ref = f"{user}/{slug}"
    work = Path(keep_dir or os.environ.get("MAYA_KAGGLE_DIR") or tempfile.mkdtemp(prefix="maya_kaggle_"))
    src = work / "kernel"
    src.mkdir(parents=True, exist_ok=True)
    (src / "maya_kernel.py").write_text(build_kernel({"texts": texts, "voice": voice, "seed": seed, "takes": takes, "lang": "bn"}))
    (src / "kernel-metadata.json").write_text(json.dumps({
        "id": ref, "title": slug, "code_file": "maya_kernel.py", "language": "python", "kernel_type": "script",
        "is_private": True, "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=1))
    log.info("Maya 2 (%s) on Kaggle: pushing %d sentences x %d takes to %s", voice, len(texts), takes, ref)
    print(_kaggle("kernels", "push", "-p", str(src), "--accelerator", "NvidiaTeslaT4"))
    t0, status = time.time(), ""
    time.sleep(30)
    while time.time() - t0 < wait_minutes * 60:
        try:
            out = _kaggle("kernels", "status", ref, timeout=120)
            status = (re.search(r'status "?([\w.]+)', out) or re.search(r"(\w+)\s*$", out.strip())).group(1).lower()
        except Exception as e:  # noqa: BLE001  transient API errors: keep polling
            log.info("status poll failed: %s", e)
        log.info("Kaggle run %s: %s (%.0f min)", ref, status or "?", (time.time() - t0) / 60)
        if any(s in status for s in ("complete", "error", "cancel")):
            break
        time.sleep(60)
    dl = work / "output"
    dl.mkdir(exist_ok=True)
    try:
        _kaggle("kernels", "output", ref, "-p", str(dl), "--force", timeout=1800)
    except Exception as e:  # noqa: BLE001
        log.warning("downloading the Kaggle output failed: %s", e)
    for name in ("maya_log.txt",):
        if (dl / name).exists():
            log.info("Kaggle %s (tail):\n%s", name, (dl / name).read_text()[-4000:])
    res = dl / "maya_result.npz"
    if "complete" not in status or not res.exists():
        logs = sorted(dl.glob("*.log"))
        tail = logs[0].read_text()[-3000:] if logs else ""
        raise RuntimeError(f"Kaggle run ended with status {status or 'timeout'}; no result. {tail}")
    z = np.load(io.BytesIO(res.read_bytes()))
    meta = json.loads(bytes(z["_meta"]).decode())
    log.info("Kaggle Maya run used mode %s", meta["mode"])
    out: dict[str, list[bytes]] = {}
    for i, t in enumerate(meta["texts"]):
        out[t] = [z[f"{i}_{k}"].tobytes() for k in range(meta["takes"]) if z[f"{i}_{k}"].size]
    return out
