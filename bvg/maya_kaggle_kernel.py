"""Runs ON KAGGLE (free T4 GPU, no credit card): voices a list of Bengali sentences with Maya 2 Native.

bvg/maya_kaggle.py embeds the job (texts, voice, seed, takes) in the JOB line below and pushes this file as a
private Kaggle script; the result is /kaggle/working/maya_result.npz (int16 PCM, 24 kHz) + maya_log.txt.

Maya 2's engine was built for newer GPUs (bf16 + Triton kernels + CUDA graphs). A T4 (sm75) lacks native
bf16 and some Triton features, so the engine is run on its plain-PyTorch paths: 'gather' attention instead
of the Triton kernel, fused RoPE / fused depth kernels off. The modes below are tried in order until a
smoke-test sentence comes out plausible; the log records which one worked.
"""
import base64
import json
import os
import subprocess
import sys
import sysconfig
import time
from pathlib import Path

JOB = "__JOB__"  # replaced by bvg/maya_kaggle.py with base64(JSON)
SRC = "__SRC__"  # base64 of this file with JOB filled in: the per-mode worker processes run it
MAYA = "maya3 @ git+https://github.com/MayaResearch/maya2-native@c6b376868e268551d065c4206193e96257bef4a1"
WORK = Path("/kaggle/working") if Path("/kaggle/working").exists() else Path.cwd()
LOG = WORK / "maya_log.txt"
MODES = [  # name, use CUDA graphs, cast bf16 -> fp16
    ("bf16-gather-graphs", True, False),
    ("bf16-gather-eager", False, False),
    ("fp16-gather-graphs", True, True),
    ("fp16-gather-eager", False, True),
]


def say(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True)
    with LOG.open("a") as f:
        f.write(msg + "\n")


def sh(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    say(f"$ {cmd}\n{(p.stdout + p.stderr)[-3000:]}")
    return p.returncode


def patch(fp16: bool):
    """Point the engine at the plain-PyTorch attention path (and optionally fp16 everywhere)."""
    lib = Path(sysconfig.get_paths()["purelib"])
    files = [lib / "maya3/engine.py", *(lib / "serve").glob("*.py"), lib / "scripts/s2_serve_controls.py",
             *(lib / "tts").rglob("*.py")]
    for f in files:
        if not f.exists():
            continue
        orig = f.with_suffix(f.suffix + ".orig")
        if not orig.exists():
            orig.write_text(f.read_text())
        src = orig.read_text()
        if f.name == "engine.py" and f.parent.name == "maya3":
            src = src.replace('attention="triton"', 'attention="gather"')
        if fp16:
            src = src.replace("torch.bfloat16", "torch.float16")
        f.write_text(src)


def worker(mode: str):
    """Load Maya once, smoke-test one sentence, then voice the whole job (exit 3 = smoke test failed)."""
    import numpy as np
    import torch
    from concurrent.futures import ThreadPoolExecutor

    _, graphs, _ = next(m for m in MODES if m[0] == mode)
    job = json.loads(base64.b64decode(JOB))
    say("torch", torch.__version__, "cuda", torch.version.cuda, torch.cuda.get_device_name(0))
    from maya3 import Maya3TTS

    t0 = time.time()
    tts = Maya3TTS.from_pretrained("maya-research/maya2-native", max_seats=8, use_graphs=graphs,
                                   fuse_rope=False, fused_depth=False, fuse_proj=False, depth_dtype="fp16")
    say(f"[{mode}] loaded in {time.time() - t0:.0f}s")

    def gen(text, seed):
        w = tts.generate(text, lang=job.get("lang", "bn"), voice=job["voice"], normalize=True, seed=seed)
        return (np.clip(np.asarray(w, dtype=np.float32), -1, 1) * 32767).astype(np.int16)

    probe = "সন্ধ্যা নামছিল গ্রামের পথে, আর দূরে কোথাও একটা শাঁখ বেজে উঠল।"
    t0 = time.time()
    a = gen(probe, 1)
    dur = len(a) / 24000
    rms = float(np.sqrt(np.mean((a.astype(np.float32) / 32767) ** 2))) if len(a) else 0.0
    cps = len(probe) / max(dur, 1e-3)
    say(f"[{mode}] smoke test: {dur:.2f}s audio in {time.time() - t0:.1f}s, rms {rms:.3f}, {cps:.1f} chars/s")
    if not (1.0 < dur < 15 and rms > 0.01 and 5 <= cps <= 28):
        sys.exit(3)

    texts, takes, seed = job["texts"], int(job.get("takes", 2)), int(job.get("seed", 7))
    tasks = [(i, k) for i in range(len(texts)) for k in range(takes)]
    out, fails = {}, 0
    t0 = time.time()

    def one(ik):
        i, k = ik
        try:
            return ik, gen(texts[i], seed + i + 100003 * k)
        except Exception as e:  # noqa: BLE001
            say(f"sentence {i} take {k} failed: {e}")
            return ik, np.zeros(0, np.int16)

    with ThreadPoolExecutor(8) as ex:  # concurrent requests are batched on the GPU by the engine
        for n, ((i, k), pcm) in enumerate(ex.map(one, tasks), 1):
            out[f"{i}_{k}"] = pcm
            fails += pcm.size == 0
            if n % 50 == 0:
                say(f"[{mode}] {n}/{len(tasks)} clips, {time.time() - t0:.0f}s")
    audio_s = sum(v.size for v in out.values()) / 24000
    say(f"[{mode}] done: {len(tasks)} clips ({fails} failed), {audio_s / 60:.1f} min audio in {time.time() - t0:.0f}s")
    np.savez_compressed(WORK / "maya_result.npz", **out,
                        _meta=np.frombuffer(json.dumps({"mode": mode, "texts": texts, "takes": takes}).encode(), np.uint8))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--worker":
        return worker(sys.argv[2])
    LOG.write_text("")
    sh("nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv")
    if sh(f'pip install -q "{MAYA}" --extra-index-url https://download.pytorch.org/whl/cu128'):
        sys.exit("pip install failed")
    me = Path("/tmp/maya_worker.py")
    me.write_bytes(base64.b64decode(SRC))
    for name, _, fp16 in MODES:
        patch(fp16)
        say(f"=== trying mode {name}")
        p = subprocess.run([sys.executable, str(me), "--worker", name], capture_output=True, text=True)
        say(p.stderr[-6000:])  # the worker logs its own progress
        if p.returncode == 0 and (WORK / "maya_result.npz").exists():
            say(f"SUCCESS with mode {name}")
            return
        say(f"mode {name} failed (exit {p.returncode})")
    sys.exit("no mode worked")


if __name__ == "__main__":
    main()
