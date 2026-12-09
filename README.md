# ClaudeCKdigital – automatic daily Bengali story videos

A fully automatic pipeline that writes, narrates, illustrates, edits, quality-checks and uploads one
Bengali YouTube video every day. It runs on GitHub Actions with free tools only. The format copies
the *style* of story channels like
["কলকাতা থেকে ঢাকা নৌকায়: ডাকাত আর ঝড়"](https://youtu.be/5vq7eq033D0): an immersive, illustrated
story about life in old Bengal (সেকালের বাংলা), told by one narrator, with a bold parchment-and-red
thumbnail.

## The algorithm

```
            ┌──────────────┐  next unused topic (data/topics.yaml, history.json); LLM invents more
 1 TOPIC    │ topics.py    │
            └──────┬───────┘
            ┌──────▼───────┐  outline → chapters → ~45 scenes (Bengali narration + English image prompt)
 2 SCRIPT   │ script.py    │  LLM editor scores hook/story/language/accuracy/pacing (0-10)
            │  ↺ critique  │  ↺ rewrite flagged scenes / expand if short, until score ≥ 8 (max 3 rounds)
            └──────┬───────┘  deterministic checks: pure Bengali, exact + paraphrased repeats, length
                              (best-scoring version is kept if a revision makes things worse)
            ┌──────▼───────┐  edge-tts neural voice (bn-BD-PradeepNeural), one clip per scene,
 3 VOICE    │ tts.py       │  sentence timings for subtitles; ↺ re-synthesise bad clips; gTTS fallback
            │  ↺ length    │  measures real narration time; ↺ adds scenes until the target length
            └──────┬───────┘
            ┌──────▼───────┐  FLUX via Pollinations / Cloudflare / HF (first free provider that works)
 4 IMAGES   │ images.py    │  watermark/frame removal, comic-ink stylisation, 2304×1296 masters
            │  ↺ image QA  │  ↺ regenerate blank/dark/blurry/duplicate images with a new seed
            └──────┬───────┘
            ┌──────▼───────┐  sub-pixel Ken Burns (6 camera moves), crossfades, vignette,
 5 RENDER   │ render.py    │  burned Bengali subtitles, title + chapter cards, parallel chunked x264
            │ music.py     │  synthesised tanpura score (no Content ID risk) ducked under the voice,
            │              │  two-pass loudness normalisation to -14 LUFS / -1.5 dBTP
            │  ↺ video QA  │  ↺ resolution, fps, codecs, A/V sync, black frames, freezes, loudness,
            └──────┬───────┘     peaks, dead air, music bed 16-26 dB under voice, subtitle fit
                                 → regenerate images / re-normalise / re-mix music automatically
            ┌──────▼───────┐
 6 PACKAGE  │ thumbnail.py │  1280×720 parchment headline + red highlight word + ribbon + corner scroll
            │ pipeline.py  │  title, description with chapter timestamps, tags, AI disclosure, SRT
            └──────┬───────┘  QA report (report.md/json) + contact sheet of frames
            ┌──────▼───────┐
 7 PUBLISH  │ upload.py    │  YouTube Data API v3, only if every blocking QA gate passed
            └──────────────┘
```

## Free services used

| Purpose | Default (no key) | Better free option (add the GitHub secret) |
|---|---|---|
| Script LLM | Pollinations text API | `GEMINI_API_KEY` (Google AI Studio free tier, best Bengali), `GROQ_API_KEY` |
| Narration | Microsoft Edge neural TTS (`edge-tts`) | – |
| Images | Pollinations keyless (watermark cropped off, lower quality) | `POLLINATIONS_TOKEN` (free account at enter.pollinations.ai), or `CF_ACCOUNT_ID` + `CF_API_TOKEN` (Cloudflare Workers AI free quota), `HF_TOKEN` |
| Music | built-in synthesiser | royalty-free tracks in `assets/music/` |
| Rendering | FFmpeg + OpenCV + Pillow/raqm | – |
| Hosting/scheduling | GitHub Actions cron | – |
| Upload | YouTube Data API v3 (free quota) | – |

**Quality note:** with no keys at all the pipeline works end to end. The keyless services are the
weak point:

* The keyless image model ("sana") sometimes draws anachronisms or off-culture faces.
* The keyless LLM is rate-limited and cuts answers off after about 1,500 tokens, so scripts come out
  serviceable rather than excellent.

Two free keys fix most of this:

* `GEMINI_API_KEY` gives better Bengali writing, whole-chapter generation, and a **vision QA** pass
  that rejects off-scene, anachronistic or inappropriate images.
* `POLLINATIONS_TOKEN` or Cloudflare gives FLUX images.

**GitHub Actions minutes:** this repository is private, and the free plan includes 2,000 minutes a
month. A keyless run takes about 60 minutes on GitHub's 2-core runner, which is about 1,800 minutes
a month, too close to the limit. With a Gemini key a run takes about 25 minutes, or about 750 minutes
a month.

## Setup (one time, about 20 minutes)

1. **Script and image keys** (recommended): in *GitHub → Settings → Secrets and variables → Actions*,
   add `GEMINI_API_KEY` (https://aistudio.google.com/apikey) and `POLLINATIONS_TOKEN`
   (https://enter.pollinations.ai). Cloudflare (`CF_ACCOUNT_ID`, `CF_API_TOKEN` with Workers AI
   permission) is an alternative image source.
2. **YouTube upload**: follow the steps at the top of `tools/get_youtube_token.py`. Run it on your own
   computer, then add `YT_CLIENT_ID`, `YT_CLIENT_SECRET` and `YT_REFRESH_TOKEN` as secrets.
   * In the OAuth consent screen, set the app to **In production**. While it is in *Testing*,
     refresh tokens expire after 7 days.
   * Google locks videos uploaded through an **unaudited** API project to *private*. To publish them
     automatically as public, request the free YouTube API compliance audit
     (https://support.google.com/youtube/contact/yt_api_form). Until it is approved, the bot uploads
     privately and you click *Publish* in YouTube Studio.
   * Custom thumbnails need a phone-verified channel.
3. Merge this branch into `main`. Scheduled workflows only run from the default branch.
4. Optional: edit `config.yaml` (channel name, voice, length, privacy, scheduled publish hour) and
   `data/topics.yaml`.

Each run uploads `final.mp4`, the thumbnail, the QA report and a contact sheet as a workflow
artifact, kept for 7 days. Use *Actions → Daily Bengali video → Run workflow* to make one on demand,
with an optional topic and with upload switched off for a dry run.

## Run locally

```bash
sudo apt-get install ffmpeg libraqm0
pip install -r requirements.txt
python -m pytest -q                          # offline tests incl. a tiny full render
python -m bvg run --workdir output/test      # make a video (add --upload to publish)
python -m bvg run --topic "Life of a Sundarbans honey collector in the 1880s" --minutes 8
```

Expect about 45-60 minutes per video with no keys at all: the keyless LLM allows one reply every 45 s. With `GEMINI_API_KEY` the script stage takes about 2 minutes, and the whole run about 15-20 minutes.

Re-running with the same `--workdir` resumes. The script, voice clips and images are cached.

## Repository layout

```
bvg/            pipeline package (see diagram above)
assets/fonts/   Hind Siliguri, Baloo Da 2, Noto Serif Bengali (SIL OFL)
assets/music/   optional royalty-free music
data/           topics.yaml (seed topics) + history.json (published videos)
tests/          offline tests
tools/          get_youtube_token.py
.github/workflows/daily-video.yml   daily cron job
```

## Responsible-use notes

* The video description includes a disclosure that the images and voice are AI-generated, and that
  the story is a dramatisation in a historical setting. `containsSyntheticMedia` is set on upload.
* The script prompt tells the LLM not to invent exact dates, numbers or quotations. History is
  still LLM-written, so check the script (`script.json` in the artifact) for facts that matter.
* The seed topics are original premises in the same genre as the reference. They do not copy the
  reference video's story.
