"""Maya 2 Native (maya-research/maya2-native, Apache-2.0) on CPU: no GPU, no account, no card.

Maya's own serving engine is CUDA-only (CUDA graphs, Triton). This runs the same model through plain
PyTorch instead: the HF backbone with a KV cache, and the engine's depth decoder body
(serve/fast_depth.FastDepth._compute, without CUDA-graph capture). It uses the engine's sampling and stop
rules: codebook-0 temperature 0.9, top-k 64, presence penalty 0.8 over 12 frames, and controlled <aeos> stop
with hazard. Several sentences are decoded as one batch (left-padded prompts + attention mask).

Measured on 4 CPU cores (fp32): about 2x real time with batch 8, so roughly 25 min for an 11-minute
narration. Peak memory is about 14 GB.

Run in its own venv (torch 2.8 CPU + transformers 5.6.2 + maya3), see .github/workflows/daily-video.yml:
    python -m bvg.maya_cpu IN.json OUTDIR      # IN.json: {"texts": [...], "voice": "Siddhant", "seed": 7}
writes OUTDIR/<i>.wav (24 kHz) for each text and OUTDIR/done.json.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

LANG = "bn"


def _load(voice: str, batch: int):
    import numpy as np
    import torch
    from maya3 import guards as G
    from maya3 import hub
    import maya3.engine as ME
    from maya3.prompt import MODES, VoiceRegistry, load_named_voices
    from scripts import s2_serve_controls as S
    from serve.fast_depth import FastDepth
    from transformers import MimiModel
    from tts.data.packing_v2 import PackerV2
    from tts.model.load_s3 import load_model_for_eval

    r = hub.resolve("maya-research/maya2-native")
    mcfg = {"model": {"backbone": str(r["backbone_dir"]), "attn": "sdpa"}, "data": {"max_tokens": 8192}}
    model, _ = load_model_for_eval(str(r["ckpt"]), device="cpu", dtype=torch.float32, cfg=mcfg,
                                   config=str(ME.ROOT / "configs/s3_fresh_v1.yaml"), amortize_frac=1.0,
                                   require_anchor=True, verbose=False)
    model.depth.float()
    model.eval()
    reg = VoiceRegistry()
    load_named_voices(reg, r["voices_json"])
    v = reg.get(voice)
    builder = v.builder or ME.DEFAULT_BUILDER
    packer = PackerV2(model.backbone.tokenizer, model.backbone.token_ids, max_tokens=8192)
    v.prefix = builder.prefix(packer, v)
    _, use_mem = MODES[v.mode]
    refs = (torch.zeros(1, 1, 192) if v.ecapa is None
            else torch.as_tensor(np.asarray(v.ecapa, np.float32).reshape(1, 1, 192)))
    with torch.inference_mode():
        mem = model.depth.spk_memory(refs, "ecapa", null_mask=torch.tensor([not use_mem]))
    fd = FastDepth(model, batch, dtype=torch.float32, temp=0.7, top_k=64, seed=11)
    for k in range(batch):
        fd.set_speaker(k, mem, torch.ones(1, 1, dtype=torch.bool))
    d = model.depth  # FastDepth holds its own copy: drop the reference stack, as the engine does (-2 GB)
    for name in ("groups", "cross", "heads", "code_lo", "code_up", "in_proj", "level_emb", "norm"):
        if hasattr(d, name):
            delattr(d, name)
    mimi = MimiModel.from_pretrained(str(r["mimi_dir"])).eval()
    env = dict(model=model, fd=fd, mimi=mimi, v=v, builder=builder, packer=packer, S=S,
               prior=S.load_prior(str(ME.ROOT / "configs/text_frames_prior.json")), dur=G.DurationPrior(),
               guards=ME.EngineConfig().guards)
    return env


def _plan(env, piece):
    """Prompt embedding, frame cap and minimum for one piece, the way the engine plans it."""
    import torch

    S, g = env["S"], env["guards"]
    ex = env["builder"].example(env["packer"], env["v"], piece, LANG)
    with torch.inference_mode():
        emb, _ = S.prompt_from_example(ex, env["model"], "cpu", torch.float32, 32)
    ef, er = S.expected_frames(env["prior"], LANG, len(piece))
    cap = min(1500, int(2.0 * (ef + er) + 40))
    if g.enabled:
        cap = min(cap, max(int(ef * 0.5) + 8, env["dur"].cap_frames(piece, LANG, g.dur_k, g.dur_margin_s)))
    return emb, cap, max(4, int(0.5 * ef)), ef


def _speak_batch(env, prompts, caps, mins, cb0_temp=0.9, top_k=64, rep=0.8, win=12):
    import torch
    from tts.tokens import AEOS_CLASS

    model, fd = env["model"], env["fd"]
    B, T = len(prompts), max(x.shape[1] for x in prompts)
    x = torch.zeros(B, T, prompts[0].shape[-1])
    mask = torch.zeros(B, T, dtype=torch.long)
    for i, pr in enumerate(prompts):  # left padding; RoPE is relative, so real tokens attend exactly as unpadded
        x[i, T - pr.shape[1]:] = pr[0]
        mask[i, T - pr.shape[1]:] = 1
    with torch.inference_mode():
        h, past = model.backbone(x, attention_mask=mask, use_cache=True)
        h = h[:, -1]
        slots = torch.arange(B)
        out, hist, H, done = [[] for _ in range(B)], [[] for _ in range(B)], [0.0] * B, [False] * B
        for t in range(max(caps)):
            logits = model.backbone.cb0_logits(h).float() / cb0_temp
            for i in range(B):
                if hist[i]:
                    seen = torch.tensor(sorted(set(hist[i][-win:])), dtype=torch.long)
                    logits[i, seen[seen != AEOS_CLASS]] -= rep
            kth = logits.topk(top_k, -1).values[:, -1:]
            p = logits.masked_fill(logits < kth, -float("inf")).softmax(-1)
            for i in range(B):
                if done[i]:
                    continue
                if t >= caps[i]:
                    done[i] = True
                    continue
                pa = float(p[i, AEOS_CLASS])
                if t >= mins[i]:
                    H[i] = 1 - (1 - H[i]) * (1 - pa)
                    if int(p[i].argmax()) == AEOS_CLASS or pa >= 0.35 or H[i] >= 0.6:
                        done[i] = True
            if all(done):
                break
            q = p.clone()
            q[:, AEOS_CLASS] = 0
            cb0 = torch.multinomial(q / q.sum(-1, keepdim=True), 1)[:, 0]
            codes, fb = fd._compute(slots, h.float(), cb0)
            for i in range(B):
                if not done[i]:
                    hist[i].append(int(cb0[i]))
                    out[i].append(codes[i])
            mask = torch.cat([mask, torch.ones(B, 1, dtype=torch.long)], 1)
            h, past = model.backbone(fb[:, None], attention_mask=mask, past_key_values=past, use_cache=True)
            h = h[:, -1]
    return [torch.stack(o, -1) if o else torch.zeros(32, 0, dtype=torch.long) for o in out]


def synth(texts: list[str], outdir: Path, voice: str = "Siddhant", seed: int = 7, batch: int = 8):
    import numpy as np
    import soundfile as sf
    import torch
    from maya3.text import normalise_text

    torch.set_num_threads(int(os.environ.get("MAYA_THREADS", os.cpu_count() or 4)))
    torch.manual_seed(seed)
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    env = _load(voice, batch)
    print(f"maya_cpu: model loaded in {time.time() - t0:.0f}s, {len(texts)} texts, batch {batch}", flush=True)
    jobs = []  # (text index, piece number, prompt, cap, minimum, expected frames)
    for i, text in enumerate(texts):
        for k, piece in enumerate(env["S"].split_text(normalise_text(text, LANG), LANG, env["prior"], 20.0)):
            emb, cap, mn, ef = _plan(env, piece)
            jobs.append((i, k, emb, cap, mn, ef))
    jobs.sort(key=lambda j: j[5])  # similar lengths share a batch: less time spent on finished rows
    codes: dict[tuple[int, int], object] = {}
    t1, made = time.time(), 0.0
    for b in range(0, len(jobs), batch):
        grp = jobs[b:b + batch]
        pad = batch - len(grp)
        outs = _speak_batch(env, [j[2] for j in grp] + [grp[-1][2]] * pad, [j[3] for j in grp] + [1] * pad,
                            [j[4] for j in grp] + [0] * pad)
        for j, o in zip(grp, outs):
            codes[(j[0], j[1])] = o
            made += o.shape[-1] / 12.5
        el = time.time() - t1
        print(f"maya_cpu: {min(b + batch, len(jobs))}/{len(jobs)} pieces, {made:.0f}s audio in {el:.0f}s "
              f"(x{el / max(made, 1e-3):.2f} real time)", flush=True)
    for i in range(len(texts)):
        parts = [codes[key] for key in sorted(k for k in codes if k[0] == i)]
        c = torch.cat(parts, -1)
        if c.shape[-1]:
            with torch.inference_mode():
                w = env["mimi"].decode(c[None].long())[0][0, 0].float().numpy()
        else:
            w = np.zeros(0, np.float32)
        sf.write(outdir / f"{i}.wav", w, 24000, subtype="PCM_16")
    (outdir / "done.json").write_text(json.dumps({"n": len(texts), "seconds": round(time.time() - t0, 1),
                                                  "audio_seconds": round(made, 1)}))


if __name__ == "__main__":
    job = json.loads(Path(sys.argv[1]).read_text())
    synth(job["texts"], Path(sys.argv[2]), voice=job.get("voice", "Siddhant"), seed=int(job.get("seed", 7)),
          batch=int(job.get("batch", 8)))
