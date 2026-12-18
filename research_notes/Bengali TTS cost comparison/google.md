# Google TTS options for daily Bengali story narration: pricing, limits, Bengali suitability (as of 18 Dec 2026)

Workload assumed throughout: 5,500 Bengali characters, about 540 s of audio per episode, 30 episodes a month, plus an optional 30% re-take allowance.

Notes on sources: ai.google.dev/gemini-api/docs/* now returns a 301 redirect to aistudio.google.com/docs/*. cloud.google.com/text-to-speech/docs/* redirects to docs.cloud.google.com/text-to-speech/docs/*. **None of the fetched Google pages showed a "last updated" date.** The only dates are the ones on the pages themselves: model release and shutdown dates, the "September 2026" latest update on the model page, and price-change dates. All pages were fetched on 18 Dec 2026.

## 1. Gemini API TTS models: list, status, prices, free tier, rate limits, tokens per second, Bengali

### Takeaway
The current Gemini API TTS models are **gemini-3.8-flash-tts** and **gemini-3.8-flash-lite-tts**, both released 22 Sep 2026. The older gemini-2.5-flash-preview-tts, gemini-2.5-pro-preview-tts and gemini-3.1-flash-tts-preview all **shut down on 30 Jan 2027**. Prices for the 3.8 models **double on 1 Jan 2027**: Flash goes from $9 to $18 per 1M audio tokens and Flash-Lite from $6 to $12. Audio is officially billed at 25 tokens per second. "Bangla" is listed as supported. Free-tier RPM and RPD numbers are not published in the docs; they appear only inside AI Studio.

### Cited Findings
**Models and lifecycle (deprecations page)**
- gemini-3.8-flash-tts: released "September 22, 2026", "No shutdown date announced" — [Gemini API deprecations](https://aistudio.google.com/docs/deprecations)
- gemini-3.8-flash-lite-tts: released "September 22, 2026", "No shutdown date announced" — [Gemini API deprecations](https://aistudio.google.com/docs/deprecations)
- gemini-3.1-flash-tts-preview: released 26 Feb 2026, **shutdown 30 Jan 2027**, replacement "gemini-3.8-flash-tts or gemini-3.8-flash-lite-tts" — [Gemini API deprecations](https://aistudio.google.com/docs/deprecations)
- gemini-2.5-flash-preview-tts: released 20 May 2025, **shutdown 30 Jan 2027**, same replacement — [Gemini API deprecations](https://aistudio.google.com/docs/deprecations)
- gemini-2.5-pro-preview-tts: released 20 May 2025, **shutdown 30 Jan 2027**, same replacement — [Gemini API deprecations](https://aistudio.google.com/docs/deprecations)
- The speech-generation page lists the 3.8 Flash TTS, 3.8 Flash-Lite TTS, 3.1 Flash TTS Preview and 2.5 Pro Preview TTS models. It describes Flash-Lite as a "replacement for gemini-3.1-flash-tts-preview" — [Speech generation docs](https://aistudio.google.com/docs/speech-generation)
- No "Gemini 3.x Pro TTS" model appears on any page I fetched.

**Status of the 3.8 models: sources conflict, flag this**
- The Gemini API docs list the 3.8 models under "Gemini 3 models", not under "Preview models", and do not label them preview — [Deprecations](https://aistudio.google.com/docs/deprecations), [Model page](https://aistudio.google.com/docs/models/gemini-3.8-flash-tts)
- The Cloud TTS Gemini-TTS page has a note saying 3.8 Flash TTS and 3.8 Flash-Lite TTS are GA. They are missing from that page's model tables — [Cloud Gemini-TTS docs](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts)
- The Cloud TTS pricing page and the Vertex AI pricing page both label them "(Preview)" — [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing), [Vertex AI pricing](https://cloud.google.com/vertex-ai/generative-ai/pricing)

**Gemini API prices (USD per 1M tokens; text in / audio out)**

| Model | Standard in | Standard out | Batch in | Batch out | Free tier |
|---|---|---|---|---|---|
| 3.8 Flash TTS (through 31 Dec 2026) | $0.50 | $9.00 | $0.25 | $4.50 | Free of charge (standard); batch not available |
| 3.8 Flash TTS (from 1 Jan 2027) | $1.00 | $18.00 | $0.50 | $9.00 | same |
| 3.8 Flash-Lite TTS (through 31 Dec 2026) | $0.50 | $6.00 | $0.25 | $3.00 | same |
| 3.8 Flash-Lite TTS (from 1 Jan 2027) | $1.00 | $12.00 | $0.50 | $6.00 | same |
| 3.1 Flash TTS Preview | $1.00 | $20.00 | $0.50 | $10.00 | Free of charge (standard) |
| 2.5 Flash Preview TTS | $0.50 | $10.00 | $0.25 | $5.00 | Free of charge (standard); free-tier usage "may be used to improve products" |
| 2.5 Pro Preview TTS | $1.00 | $20.00 | $0.50 | $10.00 | **Not available** |

Source for all rows: [Gemini API pricing](https://aistudio.google.com/docs/pricing). The page does not label each row's status.

**Tokens per second and limits**
- "Audio tokens correspond to 25 tokens per second of audio." This comes from the 3.8 Flash TTS model page, and the Cloud TTS pricing page says the same, so it is official, not just a forum claim — [Model page](https://aistudio.google.com/docs/models/gemini-3.8-flash-tts); [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- 3.8 Flash TTS limits: input 8,192 tokens, output "16,384 (Gemini API serving limit)". The model page says "Latest update: September 2026" — [Model page](https://aistudio.google.com/docs/models/gemini-3.8-flash-tts)
- The Cloud docs say audio is capped at about 655 s: "If the input text results in the audio exceeding 655 seconds, the audio is truncated" — [Cloud Gemini-TTS docs](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts)

**Rate limits**
- The rate-limits page lists **no RPM, TPM or RPD for TTS models**. It says the limits "can be viewed in Google AI Studio" and that "Specified rate limits are not guaranteed." The only TTS figures are batch enqueued-token limits: 2.5 Pro TTS 25,000 / 100,000 / 1,000,000 and 2.5 Flash TTS 100,000 / 100,000 / 4,000,000 for Tiers 1 / 2 / 3 — [Gemini API rate limits](https://aistudio.google.com/docs/rate-limits); [AI Studio rate-limit page](https://aistudio.google.com/rate-limit)

**Bengali**
- The speech-generation page lists "Bangla" as supported by both 3.8 models. Flash supports "over 130 languages" and Flash-Lite "over 100". The language is auto-detected, and no bn-BD or bn-IN code is given — [Speech generation docs](https://aistudio.google.com/docs/speech-generation)
- The page recommends keeping inline style tags in English for non-English transcripts. Multi-speaker output is limited to 2 speakers. The default output is WAV with a 44-byte header, so strip the header before concatenating chunks — [Speech generation docs](https://aistudio.google.com/docs/speech-generation)

### Inferences
- One 540 s episode is 540 × 25 = **13,500 audio tokens**. That is under the 16,384 output cap (about 655 s), so an episode could in principle be made in one call. The forum reports in section 4 argue for chunking anyway.
- Any build that starts now should target 3.8 Flash or Flash-Lite. The 2.5 and 3.1 previews stop working 6 weeks from now. The December 2026 promo prices are not relevant for steady-state budgeting; use the 2027 prices.
- The free tier on 3.8 Flash and Flash-Lite could bring the cost to $0. However, the docs publish no RPD figure, and free-tier data may be used by Google, which matters for unpublished stories. 30 to 40 calls a month is probably within free limits, but I could not verify this.

### Gaps
- Free-tier and Tier 1 RPM and RPD for the 3.8 TTS models are not in the public docs; they are visible only in the AI Studio console.
- Whether 3.8 Flash and Flash-Lite TTS are GA or Preview: Google's own pages contradict each other.
- I found no published count of Gemini text tokens per Bengali character. Input cost is computed below using an upper bound of about 1 token per character.

## 2. Google Cloud Text-to-Speech: prices, free tier, Bengali voices, billing, request limits

### Takeaway
Chirp 3 HD costs $30 per 1M characters with 1M free characters a month. That covers the whole workload (165k characters, or 214.5k with re-takes), so **Chirp 3 HD is effectively $0 a month**, and only $4.95 to $6.44 a month even if the free tier did not apply. Chirp 3 HD has 30 bn-IN voices but **no bn-BD voices**. Bengali also has WaveNet and Standard voices, but no Neural2 or Studio voices. A billing account is required.

### Cited Findings
- Prices per 1M characters, with free characters per month in parentheses: Chirp 3 HD $30 (1M free); Instant custom voice $60 (no free tier); Studio $160 (1M); Neural2 $16 (1M); Polyglot (Preview) $16 (1M); WaveNet $4 (4M); Standard $4 (4M) — [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Billing: "You must enable billing to use Text-to-Speech, and will be automatically charged if your usage exceeds the number of free characters allowed per month." Spaces, newlines and SSML tags (except mark) count as characters. For multibyte scripts you are charged per character, not per byte; the page's example is ja-JP — [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Free trial: the pricing page has no TTS-specific credit. The site navigation mentions "$300 in free credits" under the general Google Cloud Free Program — [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing). I did not check the current terms of the $300 credit.
- Chirp 3 HD languages include "Bengali (India) | bn-IN". There is **no bn-BD entry**. Only Punjabi (India) and Chinese (HK) are flagged Preview, so bn-IN appears to be GA, though GA is not stated explicitly. bn-IN is on the list of locales **without custom pronunciations**. Pause control and pace control (0.25 to 4.0) are available. SSML support is limited, and StreamingSynthesize supports none — [Chirp 3 HD docs](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd)
- The 30 bn-IN Chirp 3 HD voices are bn-IN-Chirp3-HD- followed by Achernar, Achird, Algenib, Algieba, Alnilam, Aoede, Autonoe, Callirrhoe, Charon, Despina, Enceladus, Erinome, Fenrir, Gacrux, Iapetus, Kore, Laomedeia, Leda, Orus, Puck, Pulcherrima, Rasalgethi, Sadachbia, Sadaltager, Schedar, Sulafat, Umbriel, Vindemiatrix, Zephyr or Zubenelgenubi. Other Bengali voices: bn-IN-Wavenet-A to D and bn-IN-Standard-A to D. There are no Bengali Neural2 or Studio voices. I saw no bn-BD voices, but only the first 100k of the page's 264k characters was read — [Voice list](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types)
- Quotas: **5,000 bytes per request**, with the note that "In some locales ... a single character is made up of multiple bytes". Chirp 3 HD is limited to 200 requests per minute, Neural2 to 1,000 and Studio to 500 — [Cloud TTS quotas](https://docs.cloud.google.com/text-to-speech/quotas)

### Inferences
- Bengali script takes 3 bytes per character in UTF-8, and spaces take 1. A 5,000-byte request therefore holds about 1,700 to 1,900 Bengali characters, so an episode needs about **3 to 4 Chirp 3 HD requests** stitched together. The Long Audio Synthesis API is an alternative, but I did not check its voice support or price.
- Chirp 3 HD voices carry an Indian (bn-IN) accent. For a Bangladeshi audience this may matter; Gemini-TTS lists bn-BD (see section 3).
- On pricing alone the Chirp 3 HD free tier makes it the cheapest high-quality option. The trade-off is that its voices cannot be steered with a style prompt the way Gemini voices can.

### Gaps
- I could not confirm whether the 1M free characters a month applies per billing account or per project.
- The rest of the voice-list page (characters 100k to 264k) was not read. bn-BD voices for other voice types could still appear there, but the Chirp 3 HD language table already rules out bn-BD for Chirp 3 HD.

## 3. Gemini TTS on Vertex AI and Cloud TTS: different pricing?

### Takeaway
Gemini-TTS is also offered through the Cloud TTS API and Vertex AI. For the 3.8 models the per-token prices are the **same as on the Gemini API** ($9 / $6 per 1M audio tokens until 31 Dec 2026, then $18 / $12). Cloud TTS has **no free tier for Gemini-TTS**. Vertex lists a promotion of 50% credit back. On Cloud TTS, bn-BD is GA for Gemini-TTS, but requests are limited to 4,000 bytes of text.

### Cited Findings
- Gemini-TTS prices on the Cloud TTS pricing page, per 1M tokens in / out: 3.8 Flash TTS (Preview) $0.50 / $9 through 31 Dec 2026, then $1 / $18. 3.8 Flash-Lite TTS (Preview) $0.50 / $6, then $1 / $12. 2.5 Flash TTS and 2.5 Flash-Lite Preview TTS $0.50 / $10. 3.1 Flash TTS (Preview) $1 / $20. 2.5 Pro TTS $1 / $20. The free usage limit is "Not available" for all Gemini-TTS models — [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Vertex AI lists the same 3.8 prices, marked Preview, with "promotional pricing: 50% credits back on net spend on the same model within a given period". The page shows no batch TTS price and no Pro TTS — [Vertex AI pricing](https://cloud.google.com/vertex-ai/generative-ai/pricing)
- Cloud and Vertex Gemini-TTS: **bn-BD (Bangla, Bangladesh) is GA**, and bn-IN is not listed. Limits are 8,192 input tokens and 16,384 output tokens. On the Cloud TTS API the text and prompt fields are each limited to ≤ 4,000 bytes, and to ≤ 8,000 bytes combined. On Vertex the contents field is limited to ≤ 8,000 bytes. Audio is capped at about 655 s, and longer output is truncated. Regions for Cloud TTS: global, us, eu, northamerica-northeast1. Vertex has global plus 13 regional endpoints. 3.1 Flash is available only in global. "The API ignores the temperature, top_k and top_p generation config parameters." — [Cloud Gemini-TTS docs](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts)
- The model names on Cloud TTS include gemini-2.5-flash-tts and gemini-2.5-pro-tts, which have no preview label there; gemini-2.5-flash-lite-preview-tts and gemini-3.1-flash-tts-preview are Preview — [Cloud Gemini-TTS docs](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts)
- Cloud quotas: gemini-2.5-flash-tts 150 QPM, gemini-2.5-pro-tts 125 QPM, gemini-3.1-flash-tts-preview has dynamic throughput limits. No 3.8 entry was listed — [Cloud TTS quotas](https://docs.cloud.google.com/text-to-speech/quotas)

### Inferences
- 4,000 bytes is about 1,300 to 1,500 Bengali characters, so an episode on Cloud TTS Gemini-TTS needs about **4 to 5 requests**. On Vertex, the 8,000-byte limit covers both the prompt and the text, which means about 2,600 characters of text and roughly 3 requests per episode.
- The Vertex 50% credit-back promotion could halve the effective cost while it lasts, but its period was not stated.
- On Cloud and Vertex, the GA status of bn-BD is clearer than on the Gemini API, which only says "Bangla".

### Gaps
- I found no Vertex batch price for TTS, and no Cloud or Vertex quota for the 3.8 TTS models.
- The duration and eligibility of the Vertex "50% credits back" promotion were not stated.

## 4. Known risks: added or skipped words, truncation, preview instability, Bengali failures

### Takeaway
Developer forum reports (not official) from 2026 describe **truncation in 30 to 40% of calls, skipped and duplicated lines, and hallucinated added lines** on the 2.5 and 3.1 TTS models. A Bengali-specific report from April 2026 says 2.5 Pro Preview TTS returned "No audio generated" even for single Bangla words. I found no forum reports yet for the 3.8 models. The 2.5 and 3.1 previews shut down on 30 Jan 2027.

### Cited Findings
- (Non-official) A thread running from Mar to Aug 2026 covers gemini-2.5-flash-tts, 2.5-pro-tts, 2.5-pro-preview-tts and 3.1-flash-tts-preview. It reports `finishReason: 'OTHER'` truncation, with output at 13 to 46% of the expected duration and 30 to 40% of calls needing retries. Safety blocks are also reported as OTHER. Other reports: hallucinated lines ("Same input, same hallucination, same position every time"), skipped and duplicated lines, voice swapping and voice drift, and volume loss on long outputs. Workarounds: chunks "under 3000 chars", checking finishReason, comparing output duration against expected duration, and BLOCK_NONE safety settings. One user saw fewer truncations on the Developer API than on Vertex. A Google rep replied "We are looking into this" on 23 Jun 2026; no fix is confirmed — [Forum: multi-speaker 7 bugs](https://discuss.ai.google.dev/t/gemini-tts-multi-speaker-mode-7-critical-bugs-after-3-weeks-in-production-finishreason-other-truncation-voice-swapping-hallucinated-lines/132776)
- (Non-official) A thread in AI Studio reports Gemini TTS consistently skipping the same line in a roughly 470-word input. Google could not reproduce it — [Forum: skips same line](https://discuss.ai.google.dev/t/gemini-tts-in-ai-studio-consistently-skips-the-same-line-in-a-1-page-470-words-input-reproducible-on-every-run/189115)
- (Non-official) 6 Apr 2026: on gemini-2.5-pro-preview-tts, Bangla (bn-BD) input returned "No audio generated" even for নমস্কার and ধন্যবাদ, with the Puck and Charon voices. There were no replies, and the thread auto-closed on 5 Nov 2026 — [Forum: Bangla no audio](https://discuss.ai.google.dev/t/bug-no-audio-generated-error-when-using-bangla-bengali-in-speech-generation/138122)
- (Non-official) Another thread reports Gemini TTS audio being cut off — [Forum: audio cutoff](https://discuss.google.dev/t/gemini-tts-audio-got-cutoff/339470)
- Official: the docs treat the text as a "verbatim transcript" but promise nothing about fidelity. "The behavior of a new or untested tag is not always predictable." — [Speech generation docs](https://aistudio.google.com/docs/speech-generation); [Cloud Gemini-TTS docs](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts)

### Inferences
- A 30% re-take allowance looks realistic for Gemini TTS, and possibly too low on older models. Chirp 3 HD is a conventional TTS model, so the risk of hallucinated or skipped words is presumably lower, but I found no source that measures this.
- The pipeline should chunk each episode (about 1,300 to 2,500 Bengali characters per call), check finishReason and duration, and ideally run an ASR comparison against the script.

### Gaps
- I found no reports for the 3.8 TTS models, whether quality reviews, Bengali tests or bug reports.
- I found no Bengali-specific quality comparison (Chirp 3 HD bn-IN against Gemini bn-BD).

## 5. Cost per episode and per month (USD)

### Takeaway
Every Google option costs under about **$11 a month** even with 30% re-takes. Chirp 3 HD is **$0** within its 1M-character free tier, or $6.44 a month at list price. The steady-state 2027 price for **Gemini 3.8 Flash TTS is about $9.70 a month** with re-takes, and **3.8 Flash-Lite about $6.54**. Batch halves the Gemini figures. The Gemini API free tier could make it $0, subject to unpublished limits.

### Cited Findings
Inputs: 25 audio tokens per second ([Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing); [Model page](https://aistudio.google.com/docs/models/gemini-3.8-flash-tts)). Prices are from [Gemini API pricing](https://aistudio.google.com/docs/pricing) and [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing).

### Inferences (calculations)
**Formulas**
- Gemini: audio tokens per episode = 540 s × 25 = 13,500. Text tokens per episode are at most about 5,700 (assuming roughly 1 token per Bengali character plus a 200-token style prompt; this is unverified, and input cost is negligible anyway).
  - Cost per episode = 13,500 × P_out / 1e6 + 5,700 × P_in / 1e6
  - Monthly = per episode × 30; with re-takes = × 30 × 1.3 = × 39
- Cloud TTS (characters): monthly characters = 5,500 × 30 = 165,000, or 214,500 with re-takes.
  - Cost = max(0, characters − free) × P / 1e6. At list price with no free tier, cost per episode = 5,500 × P / 1e6.

**Gemini (standard, non-batch)**

| Model / period | P_in / P_out | Per episode | Month (30) | Month + 30% (39) |
|---|---|---|---|---|
| 3.8 Flash TTS, 2027+ | $1 / $18 | 0.2430 + 0.0057 = **$0.249** | **$7.46** | **$9.70** |
| 3.8 Flash TTS, Dec 2026 | $0.50 / $9 | 0.1215 + 0.0029 = $0.124 | $3.73 | $4.85 |
| 3.8 Flash-Lite TTS, 2027+ | $1 / $12 | 0.1620 + 0.0057 = **$0.168** | **$5.03** | **$6.54** |
| 3.8 Flash-Lite TTS, Dec 2026 | $0.50 / $6 | 0.0810 + 0.0029 = $0.084 | $2.52 | $3.27 |
| 2.5 Flash Preview TTS (shuts down 30 Jan 2027) | $0.50 / $10 | 0.1350 + 0.0029 = $0.138 | $4.14 | $5.38 |
| 2.5 Pro Preview / 3.1 Flash Preview (shut down 30 Jan 2027) | $1 / $20 | 0.2700 + 0.0057 = $0.276 | $8.27 | $10.75 |

- **Batch** (Gemini API, 50% off): 3.8 Flash 2027 costs $0.124 per episode, $3.73 a month, or $4.85 with re-takes. 3.8 Flash-Lite 2027 costs $0.084 per episode, $2.52 a month, or $3.27 with re-takes.
- **Gemini API free tier** (3.8 Flash and Flash-Lite): $0 if 30 to 40 calls a month fit within the unpublished RPD limits. Chunking into about 3 to 5 calls per episode means roughly 120 to 200 calls a month. Free-tier data may be used by Google.
- **Cloud TTS and Vertex Gemini-TTS:** the same per-token figures as the standard table above, with no free tier. Vertex's 50% credit-back promotion could halve them while it lasts.

**Cloud TTS (character-billed)**

| Voice type (Bengali available?) | Price per 1M / free | Per episode at list price | Month, list (165k) | Month + 30%, list (214.5k) | Month after free tier |
|---|---|---|---|---|---|
| Chirp 3 HD (bn-IN, yes) | $30 / 1M | 5,500 × 30 / 1e6 = **$0.165** | $4.95 | $6.44 | **$0** (214.5k < 1M) |
| WaveNet (bn-IN, yes) | $4 / 4M | $0.022 | $0.66 | $0.86 | $0 |
| Standard (bn-IN, yes) | $4 / 4M | $0.022 | $0.66 | $0.86 | $0 |
| Neural2 (no Bengali voice) | $16 / 1M | $0.088 | $2.64 | $3.43 | $0, but not usable for Bengali |
| Studio (no Bengali voice) | $160 / 1M | $0.88 | $26.40 | $34.32 | $0, but not usable for Bengali |

- The Chirp 3 HD free tier still leaves about 785k characters a month of headroom, enough for about 4.6 times the re-take-inclusive volume.

### Gaps
- Gemini input cost uses an assumed upper bound on tokens per character, but it is under $0.006 per episode either way.
- The Gemini figures do not count audio thrown away by truncation failures, which are billed if output tokens are returned. I could not verify how Google bills truncated or failed calls.
