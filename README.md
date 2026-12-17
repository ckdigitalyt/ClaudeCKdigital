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
            ┌──────▼───────┐  engine chain, one voice per video: Maya 2 "Siddhant" on a Kaggle GPU → Chirp 3 HD
 3 VOICE    │ tts.py       │  / Gemini (keys) → SYSPIN VITS (local, keyless) → Edge → gTTS; per-sentence
            │              │  synthesis = exact subtitle timing; numbers → Bengali words; ↺ re-synth bad clips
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
| Narration | SYSPIN/IISc studio Bengali VITS voice, run locally (MIT); Edge `bn-IN-BashkarNeural` as fallback | `GOOGLE_TTS_API_KEY` (Google Cloud TTS **Chirp 3 HD**, 1M chars/month free, needs billing attached): clearly the best-sounding option; `GEMINI_TTS_API_KEY` (Gemini TTS, paid-tier key) |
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
`python -m bvg run --workdir DIR --revoice` re-generates only the narration with the current TTS chain
and re-renders the video (script and images unchanged).

### Narration voice: Maya 2 "Siddhant"

The most natural Kolkata-style (Indian Bengali) voice we found is **Maya 2 Native** (maya-research, Oct 2026,
Apache-2.0), voice **Siddhant**. The chain tries three ways to run it:

1. **`maya_cpu`, on the runner's own CPU: no GPU, account or key.** `bvg/maya_cpu.py` runs the model in plain
   PyTorch (Maya's serving engine is CUDA-only), using the engine's sampling and stop rules and 8 sentences
   per batch. On 4 cores it takes about 2× real time, so an 11-minute narration takes about 25 minutes, and
   it needs about 14 GB of RAM. The workflow installs it into its own venv (`MAYA_PYTHON`). Standard GitHub
   runners for **public** repositories have 4 cores and 16 GB of RAM, with free unlimited minutes. Runners
   for **private** repositories have 2 cores and 7 GB of RAM, which is too little, and their free minutes
   are 2,000 a month.
2. **`maya_kaggle`, on a free Kaggle T4 GPU: no credit card.** It needs a phone-verified Kaggle account and
   the secret `KAGGLE_API_TOKEN` (Kaggle → Settings → API → Generate New Token). Every sentence of the video
   goes into one private Kaggle script run (`bvg/maya_kaggle.py`, `bvg/maya_kaggle_kernel.py`).
3. **`maya_modal`**: Maya on [Modal](https://modal.com). It needs the secrets
   `MODAL_TOKEN_ID`/`MODAL_TOKEN_SECRET`, and Modal's GPUs need a payment method on the account.

If none of the three works, the video falls back to the local SYSPIN voice.

Change the voice with `tts.maya_voice`. The Bengali-trained voices are Siddhant, Anirban, Vasant, Satvik,
Nakul, Malini, Vaidehi, Jahnavi, Ahana and Charvi. `.github/workflows/maya-voice-test.yml` re-voices a saved
narration on Kaggle and publishes the MP3 and logs to the `voice-test-results` branch.

### Other narration options

No free *keyless* Bengali voice is dramatically better than the others. In ASR round-trip tests on 12
passages (character error rate, lower is better): Edge Bashkar 8.5 %, Edge Tanishaa 8.6 %, Edge Pradeep
9.1 %, SYSPIN VITS male 10.1 %. SYSPIN is the default because it is a studio recording of a native
speaker with more natural storytelling prosody, not the robotic Edge timbre. For a clear step up, create a
Google Cloud project, enable the *Cloud Text-to-Speech API*, attach a billing account (the first 1M
Chirp 3 HD characters each month are free, and one 10-minute video uses about 15k), create an API key
restricted to that API, and save it as the `GOOGLE_TTS_API_KEY` secret. The pipeline then uses it
automatically. Pick the voice with `tts.chirp_voice` in `config.yaml`.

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
