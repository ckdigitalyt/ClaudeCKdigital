# Bengali narration costs under ₹1,100 a month

Every live commercial TTS option that supports Bengali is cheap at this channel's volume. **Six routes cost ₹0**: Maya and the other open models, plus the free tiers of Google Chirp 3 HD, Google WaveNet/Standard, Azure Neural F0 and the Gemini API. The cheapest paid options cost **₹234–₹760 a month including GST**: Murf Falcon, Azure S0, Sarvam Bulbul and Gemini 3.8 Flash-Lite. Gemini 3.8 Flash at full 2027 prices costs about **₹1,056 a month**. Only ElevenLabs (₹1,869–₹2,396), Cartesia (₹5,337) and Murf Studio (₹7,188) move into thousands of rupees. Price is therefore not the deciding factor. What decides it is Bengali quality, word fidelity (whether the model adds or skips words) and how long a model will stay available. That last point matters right now. **The model the channel tested, Gemini 2.5 Flash Preview TTS, shuts down on 30 Jan 2027**, and Gemini 3.8 TTS prices **double on 1 Jan 2027** ([Gemini API deprecations](https://aistudio.google.com/docs/deprecations); [Gemini API pricing](https://aistudio.google.com/docs/pricing)). Any Gemini result needs re-testing on 3.8. The most promising untested candidate is **Google Chirp 3 HD**. It uses the same star-named voices as Gemini, is a conventional, non-generative TTS engine, and its free tier covers the workload almost five times over ([Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)).

**Basis for all figures.** Each episode is 5,500 Bengali characters (about 540 s of audio). There are 30 episodes a month, plus 30% re-takes, so **214,500 characters and 39 episode-equivalents a month**. Gemini bills 25 audio tokens per second of audio, so each episode is 13,500 output tokens ([Gemini 3.8 Flash TTS model page](https://aistudio.google.com/docs/models/gemini-3.8-flash-tts)). The exchange rate is **1 USD = ₹92.30**: the Bank of England rate for 17 Dec 2026 was 92.2975, and December traded between 92.0 and 93.0 ([Pound Sterling Live / BoE](https://www.poundsterlinglive.com/data/currencies/usd-pairs/USDINR-exchange-rate/history/2026)). **GST is 18% on every paid option.** Foreign suppliers selling to Indian individuals without a GSTIN must charge 18% IGST under the OIDAR rules ([IndiaFilings](https://www.indiafilings.com/gst/cross-border-digital-services-oidar)). Google Cloud bills through Google Cloud India and charges 18% IGST, or CGST plus SGST ([Google Payments help](https://support.google.com/paymentscenter/answer/7398224?hl=en-IN)). Sarvam is assumed to add domestic GST, though this is not verified. One USD at this rate, with GST, is ₹108.91. Bank forex markups on USD card payments are extra. "Per episode" below means monthly cost ÷ 30 published episodes, so it includes the re-take share.

## Summary table, ranked by monthly INR including GST

| # | Option | Bengali | Per episode (USD / ₹ incl. GST) | Per month (USD pre-tax / ₹ incl. GST) | Commercial use | Key risk |
|---|---|---|---|---|---|---|
| 1 | **Maya maya2-native** (current, self-hosted) | bn, 20 voices | $0 / ₹0 | $0 / ₹0 | Apache-2.0 | Free-GPU interruptions; needs CUDA 12.8, about 9.2 GB VRAM peak |
| 2 | Indic Parler-TTS / IndicF5 (self-hosted) | 6 bn speakers / cloning only | $0 / ₹0 | $0 / ₹0 | Apache-2.0 / MIT | Setup and quality check |
| 3 | **Google Chirp 3 HD**, free tier | bn-IN, 30 voices | $0 / ₹0 | $0 / ₹0 (₹701 at list price) | Paid service, billing account required | bn-IN accent only; 5,000-byte request limit |
| 4 | Google WaveNet / Standard, free tier | bn-IN, 4 + 4 voices | $0 / ₹0 | $0 / ₹0 (₹94 at list price) | As above | Older, flatter voices |
| 5 | **Azure Neural, F0 free tier** | 2 bn-IN + 2 bn-BD voices | $0 / ₹0 | $0 / ₹0 | Commercial use on F0 not verified | Standard neural voices, no styles |
| 6 | Gemini 3.8 Flash / Flash-Lite, API free tier | "Bangla" | $0 / ₹0 | $0 / ₹0 | Free-tier data "may be used to improve products" | Daily request limits not published |
| 7 | Murf API, Falcon | bn-IN, 10 voices | $0.072 / ₹7.8 | $2.15 / ₹234 | Paid API | Quality unknown; Murf's pages contradict each other on pricing |
| 8 | Azure Neural, S0 paid | as #5 | $0.107 / ₹11.7 | $3.22 / ₹351 | Yes | As #5 |
| 9 | Gemini 3.8 Flash-Lite, Batch, 2027 price | "Bangla" | $0.109 / ₹11.9 | $3.27 / ₹356 | Yes | Added or skipped words; Preview vs GA status unclear |
| 10 | Smallest.ai Lightning v3.1 | Not confirmed | ~$0.125 / ₹13.6 | ~$3.75 / ₹408 (could be 10x higher) | Paid API | Price unit and Bengali support unverified |
| 11 | **Sarvam Bulbul V4 Flash** | bn-IN, 200+ personas | $0.155 / ₹16.9 | $4.65 / ₹506 | Terms of service not checked | 2,500 characters per REST call |
| 12 | Gemini 3.8 Flash, Batch, 2027 price | "Bangla" | $0.162 / ₹17.6 | $4.85 / ₹528 | Yes | As #9 |
| 13 | Gemini 2.5 Flash Preview TTS (the model tested) | Bangla | $0.179 / ₹19.5 | $5.38 / ₹586 | Yes | **Shuts down 30 Jan 2027** |
| 14 | Google Chirp 3 HD, list price | bn-IN | $0.215 / ₹23.4 | $6.44 / ₹701 | Yes | Applies only above the free tier |
| 15 | Murf API, Gen3 | Not confirmed for Gen3 | $0.215 / ₹23.4 | $6.44 / ₹701 | Yes | Bengali unconfirmed |
| 16 | Gemini 3.8 Flash-Lite, standard, 2027 price | "Bangla" | $0.218 / ₹23.7 | $6.54 / ₹712 | Yes | As #9 |
| 17 | Sarvam Bulbul V3 | bn-IN, 37 speakers | $0.232 / ₹25.3 | $6.97 / ₹759 | As #11 | Superseded by V4 Flash |
| 18 | ElevenLabs v4 Turbo (Starter plan + PAYG, API) | bn | $0.286 / ₹31.1 | $8.58 / ₹934 | Yes on paid plans | Turbo's Bengali quality untested |
| 19 | Fish Audio s3-pro | Not confirmed | ~$0.32 / ₹35.0 | ~$9.65 / ₹1,051 | Paid plans only | Billed per byte; Bengali uses 3 bytes per letter |
| 20 | **Gemini 3.8 Flash, standard, 2027 price** | "Bangla" | $0.323 / ₹35.2 | $9.70 / ₹1,056 | Yes | As #9 |
| 21 | ElevenLabs v3/v4 (Starter + PAYG, API) | bn | $0.572 / ₹62.3 | $17.16 / ₹1,869 | Yes | v3 hallucination reports |
| 22 | ElevenLabs Creator plan, API (flat) | bn | $0.733 / ₹79.9 | $22.00 / ₹2,396 (₹1,996 on annual plan) | Yes | Credit-rate ambiguity |
| 23 | ElevenLabs Creator, website UI | bn | $1.00–1.29 / ₹109–141 | $29.92–38.83 / ₹3,259–4,229 | Yes | Overage rate estimated |
| 24 | Cartesia Sonic 3.6, Startup plan | bn | $1.63 / ₹178 | $49.00 / ₹5,337 | Yes on paid plans | The $5 Pro plan is too small |
| 25 | Murf Studio, Business plan | bn-IN | $2.20 / ₹240 | $66.00 / ₹7,188 | Yes | Overkill |
| — | Amazon Polly, OpenAI TTS, MiniMax, PlayHT, Hume, LMNT | No Bengali, or shut down | — | — | — | Excluded |

Gemini's December 2026 promotional prices are half the 2027 figures shown. They are ignored here because they expire in two weeks.

## Recommendation: keep Maya and run a five-way listening test

Maya is free, uses a commercially clean Apache-2.0 licence ([maya2-native card](https://huggingface.co/maya-research/maya2-native)) and already matches Gemini on pronunciation. The case for switching therefore rests on reliability and narration quality, not price. The channel's finding that **three of six Gemini voices added a word** is consistent with developer reports on Gemini 2.5 and 3.1 TTS. Those reports describe hallucinated lines ("same input, same hallucination, same position every time"), skipped and duplicated lines, and truncation on 30–40% of calls ([Google AI forum](https://discuss.ai.google.dev/t/gemini-tts-multi-speaker-mode-7-critical-bugs-after-3-weeks-in-production-finishreason-other-truncation-voice-swapping-hallucinated-lines/132776)). Treat this as a structural trait of prompt-driven LLM TTS, not bad luck with particular voices.

Test five candidates on the same 2–3 minute Bengali excerpt, with Maya as the baseline. Check each output word-by-word against the script; an ASR transcript diff makes this quick. The five candidates are:

1. **Chirp 3 HD bn-IN.** It is free at this volume, offers 30 voices including the Gemini voice names (Kore, Puck, Charon, Aoede and others), and its conventional synthesis should be less prone to added words. That last point is plausible but unmeasured.
2. **Gemini 3.8 Flash and 3.8 Flash-Lite.** These are the only Gemini models that will exist after January. Use the best two voices from the earlier test to see whether the extra-word problem persists.
3. **Sarvam Bulbul V4 Flash.** It costs ₹506 a month and has dedicated Bengali personas. A vendor-run benchmark scored Bulbul Bengali MOS 4.3, against 4.0 for ElevenLabs and 3.8 for Google ([Caller Digital](https://caller.digital/blog/indic-tts-benchmark-bulbul-elevenlabs-sarvam-google-ai4bharat-2026)). The benchmark's author routes traffic to Bulbul, so treat it as weak evidence.
4. **Azure bn-BD (Nabanita, Pradeep).** These are worth including only if the audience is Bangladeshi. They are the only free bn-BD voices found.
5. **ElevenLabs v4 via the API.** Its value is as a quality ceiling. At ₹1,869–₹2,396 a month it is affordable if it clearly wins.

Indic Parler-TTS is the free fallback if Maya's hosting breaks. Murf Falcon is the cheapest paid option, but there is no evidence on its quality, so add it to the test only if the five candidates above disappoint.

## Google: free Chirp 3 HD, cheap Gemini with a fidelity problem

**Gemini API.** The current models are **gemini-3.8-flash-tts** and **gemini-3.8-flash-lite-tts**, both released 22 Sep 2026 with no shutdown date ([deprecations](https://aistudio.google.com/docs/deprecations)). The 2027 prices per 1M audio tokens are **$18 for Flash and $12 for Flash-Lite**; Batch mode is half price ([pricing](https://aistudio.google.com/docs/pricing)). Both models list "Bangla" with automatic language detection. Flash covers more than 130 languages and Flash-Lite more than 100 ([speech generation docs](https://aistudio.google.com/docs/speech-generation)).

**Gemini free tier.** The free tier is "free of charge", but Google publishes no RPM or RPD limits; they are visible only inside AI Studio ([rate limits](https://aistudio.google.com/docs/rate-limits)). Free-tier data may be used by Google, which matters for unpublished stories.

**Gemini status and limits.** Google's own pages disagree on whether the 3.8 models are GA or Preview. The Cloud TTS and Vertex pricing pages label them Preview ([Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)). Output is capped at 16,384 tokens, about 655 s, and longer audio is truncated ([Cloud Gemini-TTS docs](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts)). A 540 s episode fits in one call, but chunking is the safer choice. Via Cloud TTS, Gemini-TTS has **no free tier**, lists **bn-BD as GA**, and limits each request to 4,000 bytes, about 1,300–1,500 Bengali characters, which means 4–5 calls per episode. Vertex advertises a 50% credit-back promotion of unstated length.

**Gemini Bengali risk.** One Bengali-specific bug report from April 2026 says 2.5 Pro Preview returned "No audio generated" even for single words such as নমস্কার ([forum](https://discuss.ai.google.dev/t/bug-no-audio-generated-error-when-using-bangla-bengali-in-speech-generation/138122)). No reports exist yet for 3.8, good or bad.

**Cloud Text-to-Speech** bills per character, and each Bengali character counts as one character, not three bytes. Prices are **Chirp 3 HD $30 per 1M characters with 1M free a month**, and **WaveNet and Standard $4 per 1M with 4M free**. Bengali has no Neural2 or Studio voices. A billing account is mandatory ([Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)). Chirp 3 HD has 30 bn-IN voices but **no bn-BD**. bn-IN also lacks custom-pronunciation support, though pace and pause control are available ([Chirp 3 HD docs](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd)). Requests are capped at **5,000 bytes**, about 1,700–1,900 Bengali characters, so an episode takes 3–4 calls ([quotas](https://docs.cloud.google.com/text-to-speech/quotas)).

## ElevenLabs: Bengali only on v3 and v4, cheapest through the API

**Models.** Bengali is supported **only by Eleven v4, v4 Turbo, v3 and v3 Conversational**. Multilingual v2 and Flash v2.5 lack it ([models docs](https://elevenlabs.io/docs/overview/models)), despite a stale landing page that claims otherwise. v4 became the flagship on 28 Sep 2026 ([changelog](https://elevenlabs.io/docs/changelog/2026/9/28)).

**API pricing.** API prices are **$0.08 per 1K characters for v3/v4 and $0.04 for v4 Turbo**, "the same on every plan" ([API pricing](https://elevenlabs.io/pricing/api)). The Creator plan ($22) includes 275k API characters of v3/v4, which covers the full 214.5k workload.

**UI pricing.** The website UI charges 1 credit per character against Creator's 121k credits ([pricing](https://elevenlabs.io/pricing)). Generating in the UI therefore costs roughly 2.3x more per character than the API. Verify this on the account before committing.

**Plan terms.** The Free plan has no commercial licence. Paid plans roll unused credits over for two months. Overage is now prepaid PAYG at an unpublished plan-specific rate ([PAYG docs](https://elevenlabs.io/docs/overview/administration/pay-as-you-go)). Indian customers can pay in INR or via UPI ([help](https://elevenlabs.io/docs/help-center/account/payment-billing/can-i-pay-for-my-eleven-labs-subscription-in-inr.md)). ElevenLabs does not state its GST treatment.

**Limits and quality risks.** v3 accepts at most 5,000 characters per request, so each episode needs two calls. Sources conflict on v4's limit: 10,000 or 100,000 characters. Users report v3 voices that "hallucinate words at random, repeat phrases" ([Articulate community](https://community.articulate.com/discussions/discuss/ai-text-to-speech-v3-hallucinations/1256191)). ElevenLabs itself advises chunking and regenerating glitchy sections ([troubleshooting](https://elevenlabs.io/docs/troubleshooting/overview)).

## Indian providers: Sarvam is the only clear self-serve Bengali price

**Sarvam.** **Bulbul V4 Flash costs ₹20 per 10K characters**, and V3 costs ₹30. New accounts get ₹100 of free credit, about seven episodes with re-takes on V4 Flash ([Sarvam pricing](https://www.sarvam.ai/api-pricing)). V4 Flash is marked "recommended for new integrations", but V3 remains the API default, so set the model explicitly. Sarvam recommends Bengali script input and warns that romanised text degrades quality. REST calls are capped at **2,500 characters**, so each episode needs at least three calls ([Sarvam docs](https://docs.sarvam.ai/api/models/bulbul)). Sarvam's commercial terms and whether its prices include GST were not checked.

**Smallest.ai.** It lists Lightning v3.1 at about $0.175, but the unit is ambiguous: per 10K or per 1K characters. Bengali support was documented only for its deprecated v2 model ([pricing](https://smallest.ai/pricing); [docs](https://docs.smallest.ai/waves/v-3-0-1/documentation/getting-started/models)).

**Reverie and Gnani.** Both are quote-only enterprise vendors ([Reverie](https://reverieinc.com/products/text-to-speech-api)).

**Murf.** The **Falcon API costs $0.01 per 1K characters** and comes with a $10 free credit, about 4.7 months of usage ([Murf pricing](https://murf.ai/pricing)). The API offers 10 bn-IN Falcon 2.1 voices ([voice library](https://murf.ai/api/docs/voices-styles/voice-library.md)). However, Murf's own Bengali page quotes "$0.01 per minute", which contradicts the per-character price. Either way the cost stays under ₹400.

## Other commercial options: two viable, the rest excluded

**Azure.** Azure offers **bn-IN Tanishaa and Bashkar, and bn-BD Nabanita and Pradeep**. All four are standard neural voices, with no HD or style support ([MS Learn](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)). The price is $15 per 1M characters ([Azure Retail Prices API](https://prices.azure.com/api/retail/prices)). The F0 tier includes 0.5M free characters a month ([Azure pricing](https://azure.microsoft.com/en-us/pricing/details/speech/?cdn=disable)).

**Cartesia.** Sonic 3.6 lists Bengali. The $5 Pro plan includes only 100k credits, which forces the $49 Startup plan ([Cartesia pricing](https://cartesia.ai/pricing); [models](https://docs.cartesia.ai/build-with-cartesia/tts-models/latest)). No Bengali voice names or quality data were found.

**Excluded providers.**

| Provider | Reason | Source |
|---|---|---|
| Amazon Polly | No Bengali | [AWS](https://docs.aws.amazon.com/polly/latest/dg/supported-languages.html) |
| OpenAI TTS | Bengali not on its supported list, and all `/v1/audio/speech` models **shut down 6 Jan 2027** | [OpenAI](https://developers.openai.com/api/docs/guides/text-to-speech) |
| MiniMax | No Bengali | [MiniMax](https://platform.minimax.io/docs/guides/speech-t2a-async.md) |
| PlayHT | Wound down after Meta acquired it in 2025 | [AudioStack](https://docs.audiostack.ai/v1.0/changelog/30th-july-2025-playht-deprecation-notice) |
| Hume Octave | Access ended 13 Nov 2026 | [Stork.ai](https://www.stork.ai/blog/playht-alternatives-2026.md) |
| Fish Audio | Bills per UTF-8 byte, which triples Bengali costs, and Bengali support is unconfirmed | [Fish Audio](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits) |

## Open models: three licence-clean options, one to avoid

**maya2-native** was released 25 Oct 2026. Its weights are Apache-2.0, but the bundled Kyutai Mimi codec is CC-BY-4.0, which may require attribution. It has 20 built-in voices plus zero-shot cloning. It needs an NVIDIA GPU with a CUDA 12.8 driver, with about 7.7 GB VRAM steady and 9.2 GB at peak ([HF card](https://huggingface.co/maya-research/maya2-native)). The channel already runs it, so the remaining risk is free-GPU quota or driver changes.

**Indic Parler-TTS** (Apache-2.0, 0.9B parameters) has six Bengali speakers; Arjun and Aditi are recommended. Its Bengali native-speaker score is 86.16% for the fine-tuned model ([HF card](https://huggingface.co/ai4bharat/indic-parler-tts)). It is the most credible free fallback.

**IndicF5** (MIT) clones only from a reference clip, and only with the speaker's permission ([HF card](https://huggingface.co/ai4bharat/IndicF5)).

**Meta MMS-TTS ben** is CC-BY-NC 4.0, so it **cannot be used on a monetised channel** ([HF card](https://huggingface.co/facebook/mms-tts-ben)).

## Open questions

1. **Audience accent.** Is the audience Indian or Bangladeshi? Chirp 3 HD, Sarvam and Murf offer bn-IN only, while Azure and Cloud Gemini-TTS offer bn-BD. The answer reshapes the shortlist.
2. **Gemini 3.8 fidelity.** Does Gemini 3.8 still add words, and how does Google bill truncated or failed calls? Neither is documented.
3. **Gemini free-tier limits.** What are the actual free-tier RPD limits in AI Studio? About 120–200 chunked calls a month would be needed.
4. **Free-tier commercial terms.** Does Azure's F0 tier permit commercial output, and do Sarvam's terms cover monetised YouTube use? Neither was verified.
5. **ElevenLabs billing.** How many credits do API characters actually draw on ElevenLabs Creator, and does ElevenLabs apply GST to an INR checkout?
6. **Chirp 3 HD fidelity.** Is Chirp 3 HD measurably free of added or skipped words? No source quantifies this, so the listening test is the evidence.
7. **Independent Bengali quality data.** No independent native-listener Bengali comparison across these providers exists. The only MOS figures come from a vendor with a conflict of interest.

## Conclusion

The real decision is not which provider is cheapest; it is whether any provider is more reliable than Maya. Every credible alternative costs less than a single stock-music licence, so a ₹500–₹1,000 monthly bill should not deter a switch if it buys word-perfect narration. The extra-word failure points to a design choice. Generative, prompt-steered models such as Gemini, ElevenLabs v3 and Maya itself trade fidelity for expressiveness. Conventional engines such as Chirp 3 HD, Azure and Bulbul trade the other way. For a story channel, where an inserted word is a visible error, the test should therefore weight script fidelity above timbre. Whatever wins, the pipeline should chunk each episode, check the output's duration, and compare an ASR transcript against the script, because none of these vendors guarantees verbatim output.
