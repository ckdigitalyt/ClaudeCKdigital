"""Offline tests: text utils, JSON parsing, camera maths, and a full render of a tiny
synthetic video through the real timeline/render/audio/QA code (no network)."""
import json
import wave

import numpy as np
import pytest
from PIL import Image

from bvg import qa
from bvg import script as scr
from bvg import textutil as tu
from bvg.config import load_config
from bvg.images import WORK_H, WORK_W, check_image, dhash, hamming, strip_frame
from bvg.llm import extract_json
from bvg.render import build_audio, build_timeline, camera_rect, mux, render_video, write_srt


def test_bengali_helpers():
    assert tu.bengali_ratio("আমার সোনার বাংলা") == 1.0
    assert tu.bengali_ratio("hello বাংলা") < 0.6
    assert tu.clean_narration("**১৮৫০ সালের** কথা. সে \"ভাবল\"") == "১৮৫০ সালের কথা। সে ভাবল।"
    assert tu.to_bengali_digits("12") == "১২"
    assert tu.sentences("এক। দুই! তিন?") == ["এক।", "দুই!", "তিন?"]
    long = "সেকালের বাংলায় নদীপথই ছিল সবচেয়ে বড় রাস্তা, আর সেই পথে চলত হাজার হাজার নৌকা, বজরা আর পানসি।"
    pieces = tu.chunk_for_subtitles(long, 42)
    assert all(len(p) <= 60 for p in pieces) and " ".join(pieces) == long
    assert "\n" in tu.wrap_two_lines(long[:70], 40)


def test_extract_json_tolerates_noise():
    assert extract_json('```json\n{"a": [1, 2,],}\n```') == {"a": [1, 2]}
    assert extract_json('Sure! here: {"x": "a}b"} thanks') == {"x": "a}b"}


def test_camera_rect_stays_inside():
    for cam in scr.CAMERAS:
        for p in np.linspace(0, 1, 11):
            x0, y0, rw = camera_rect(cam, p, WORK_W, WORK_H)
            rh = rw * WORK_H / WORK_W
            assert -0.01 <= x0 and x0 + rw <= WORK_W + 0.01
            assert -0.01 <= y0 and y0 + rh <= WORK_H + 0.01


def test_normalise_scenes_splits_and_cycles_cameras():
    cfg = load_config()
    long_text = " ".join(["নদীর জল কালো হয়ে এল, মাঝিরা ভয়ে চুপ করে গেল।"] * 8)
    s = {"scenes": [
        {"chapter": 0, "narration_bn": long_text, "image_prompt_en": "boat", "camera": "zoom_in"},
        {"chapter": 0, "narration_bn": "ঝড় এল।", "image_prompt_en": "storm", "camera": "zoom_in"},
    ]}
    scr.normalise_scenes(s, cfg)
    assert len(s["scenes"]) == 2  # long one split in two, tiny one merged
    cams = [x["camera"] for x in s["scenes"]]
    assert all(a != b for a, b in zip(cams, cams[1:]))


def test_strip_frame_and_image_checks():
    img = Image.new("RGB", (1024, 576), (240, 230, 200))
    inner = (np.random.default_rng(0).random((500, 940, 3)) * 255).astype(np.uint8)
    img.paste(Image.fromarray(inner), (42, 20))
    out = strip_frame(img)
    assert out.width < 1000 and out.height < 540
    assert check_image(Image.new("RGB", (640, 360), (128, 128, 128)))  # flat -> problems
    a = Image.fromarray(inner)
    assert hamming(dhash(a), dhash(a)) == 0


def _tone(path, seconds, freq):
    sr = 48000
    t = np.arange(int(sr * seconds)) / sr
    sig = 0.3 * np.sin(2 * np.pi * freq * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((sig * 32767).astype(np.int16).tobytes())


@pytest.mark.slow
def test_tiny_render_end_to_end(tmp_path):
    cfg = load_config()
    cfg["video"].update(width=640, height=360, fps=24, workers=2, min_minutes=0.05, max_minutes=2)
    rng = np.random.default_rng(1)
    scenes = []
    for i in range(3):
        arr = (rng.random((54, 96, 3)) * 255).astype(np.uint8)
        p = tmp_path / f"img{i}.jpg"
        Image.fromarray(arr).resize((WORK_W, WORK_H), Image.BICUBIC).save(p)
        w = tmp_path / f"a{i}.wav"
        _tone(w, 2.0, 220 + 60 * i)
        scenes.append({"id": i, "chapter": i, "camera": scr.CAMERAS[i], "narration_bn": "নদীর বুকে নৌকা চলছে।",
                       "image": {"path": str(p), "hash": i, "provider": "test", "stats": {"sat": 1, "std": 1}},
                       "audio": {"wav": str(w), "duration": 2.0, "engine": "edge",
                                 "sentences": [{"start": 0, "end": 2.0, "text": "নদীর বুকে নৌকা চলছে।"}]}})
    script = {"title_bn": "পরীক্ষার ভিডিও | সেকালের বাংলা", "thumbnail": {"ribbon": "পথে ডাকাত"},
              "chapters": [{"title_bn": "শুরু"}, {"title_bn": "মাঝপথ"}, {"title_bn": "শেষ"}], "scenes": scenes}
    tl = build_timeline(script, cfg, tmp_path)
    assert tl["cues"] and len(tl["cards"]) == 3
    video = render_video(tl, cfg, tmp_path)
    audio = build_audio(tl, cfg, tmp_path, None)
    final = mux(video, audio, tmp_path / "final.mp4")
    findings = {f.check: f for f in qa.check_video(final, tl, cfg)}
    for name in ("streams", "resolution", "fps", "codec", "av_sync", "loudness", "true_peak"):
        assert findings[name].ok, (name, findings[name].detail)
    srt = write_srt(tl, script, tmp_path / "c.srt").read_text(encoding="utf-8")
    assert "-->" in srt and "নৌকা" in srt
    json.dumps(tl)
