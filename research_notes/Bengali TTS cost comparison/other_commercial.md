# Other commercial TTS providers: Bengali support and pricing (as of 18 Dec 2026)

Workload used in every calculation below:
- Base text per episode: 5,500 Bengali characters, about 9 min of audio.
- Re-takes add 30%, so billed per episode = 5,500 × 1.3 = **7,150 chars** (≈ 9 × 1.3 = **11.7 min**).
- Per month, 30 episodes: 7,150 × 30 = **214,500 chars** (≈ **351 min**). Without re-takes it is 165,000 chars / 270 min.

## Microsoft Azure AI Speech (neural TTS)

### Takeaway
Azure has 4 standard neural Bengali voices: 2 for bn-IN and 2 for bn-BD. None are HD or DragonHD, and no multilingual voice is listed for Bengali. Standard neural costs $15 per 1M chars. The F0 free tier gives 0.5M neural chars a month, which covers the whole 214,500-char workload, so the cost is $0 on F0 and about $3.22/month on paid S0.

### Cited Findings
- Bengali voices are `bn-IN-TanishaaNeural` (F) and `bn-IN-BashkarNeural` (M) for India, and `bn-BD-NabanitaNeural` (F) and `bn-BD-PradeepNeural` (M) for Bangladesh. All are Standard type, with no speaking styles or roles. — [MS Learn language support (TTS tab)](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
- The language table lists no HD, DragonHD or multilingual voices for Bengali. Only the first ~100k of the page's ~229k characters were parsed, so a multilingual voice listed elsewhere on the page can't be fully ruled out. — [MS Learn language support](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
- Prices from the Azure Retail Prices API (East US, retrieved 18 Dec 2026):
  - "S1 Neural Text To Speech Characters" is **$15.00 per 1M**.
  - "Neural HD Text to Speech Characters" is **$22.00 per 1M**, effective 2026-03-01.
  - "S1 Neural Long Audio Characters" (batch) is $100 per 1M.
  - "CNV Neural HD Synthesis" is $48 per 1M.
  - "S1 Custom Neural Realtime" is $24 per 1M.
  - Commitment tiers start at 80M chars for $960/month.
  - Source: [Azure Retail Prices API](https://prices.azure.com/api/retail/prices). The public pricing page showed "$-" placeholders when fetched: [Azure Speech pricing](https://azure.microsoft.com/en-us/pricing/details/speech/?cdn=disable)
- The F0 free tier gives "0.5 million characters free per month" for Neural. No free allowance is listed for Neural HD, HD Flash or MAI-Voice. — [Azure Speech pricing](https://azure.microsoft.com/en-us/pricing/details/speech/?cdn=disable)
- The pricing page also lists newer tiers: "Neural/Neural HD Flash" and "MAI-Voice". Their dollar figures did not render. — [Azure Speech pricing](https://azure.microsoft.com/en-us/pricing/details/speech/?cdn=disable)

### Inferences
- Cost at standard neural on paid S0, $15/1M:
  - Per episode: 7,150 × $15 / 1,000,000 = **$0.107** (base only: 5,500 × 15e-6 = $0.0825).
  - Per month: 214,500 × $15 / 1,000,000 = **$3.22** (base only: $2.48).
- On F0, 214,500 is below the 500,000 free chars, so the cost is **$0/month** with about 285k chars to spare. F0 has lower concurrency and rate limits, which matters little for batch narration. I did not find a statement that F0 output bans commercial use, but I did not verify this.
- HD at $22/1M would be $4.72/month, but it doesn't apply because Bengali has no HD voices.
- Quality: these are older standard neural voices with no style control. Prosody for long-form narration is likely flatter than LLM-based TTS. This is my judgment, not from a source.

### Gaps
- I couldn't read the price on the public page. The Retail API figures are list prices for USD/East US.
- I couldn't read footnote ^3 on the Bengali voices.
- I could not confirm whether DragonHD Omni or MAI-Voice support Bengali.

## Amazon Polly

### Takeaway
Polly does not support Bengali at all. Its only Indic languages are Hindi (hi-IN) and English (Indian).

### Cited Findings
- Polly's supported-language table lists 41 languages and variants. Hindi (hi-IN) and en-IN are there; Bengali is not. — [AWS Polly supported languages](https://docs.aws.amazon.com/polly/latest/dg/supported-languages.html)

### Inferences
- Polly drops out of the cost comparison.

### Gaps
- None material.

## OpenAI TTS (gpt-4o-mini-tts, tts-1, tts-1-hd)

### Takeaway
Bengali is not on OpenAI's supported-language list. All three `/v1/audio/speech` models are deprecated and **shut down on 6 January 2027**, about 3 weeks after this note. That makes OpenAI unsuitable for a recurring production pipeline. The replacement is a Realtime-API model, not a drop-in swap.

### Cited Findings
- Prices: `gpt-4o-mini-tts` costs $0.60 per 1M text-input tokens and **$12.00 per 1M audio-output tokens**. `tts-1` costs **$15 per 1M chars** and `tts-1-hd` costs **$30 per 1M chars**. No newer speech-endpoint TTS model is listed. — [OpenAI API pricing](https://developers.openai.com/api/docs/pricing)
- The supported languages follow Whisper's list. Kannada, Marathi, Tamil and Urdu are included, but Bengali is not. Voices are "optimized for English". — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)
- `tts-1`, `tts-1-hd` and `gpt-4o-mini-tts` "will shut down on January 6, 2027". The suggested replacement, `gpt-realtime-2.1-mini`, "isn't a supported model for `/v1/audio/speech`". — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)
- OpenAI's usage policies require "a clear disclosure to end users that the TTS voice they are hearing is AI-generated". — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)

### Inferences
- If someone used it anyway (Bengali output is possible but unsupported, and quality and accent are unknown):
  - tts-1: 214,500 × $15/1M = **$3.22/month**, or $0.107 per episode.
  - tts-1-hd: 214,500 × $30/1M = **$6.44/month**, or $0.215 per episode.
- gpt-4o-mini-tts costs per audio token. OpenAI's earlier published estimate was about $0.015 per minute; that figure comes from my prior knowledge and was NOT re-verified here. At that rate, 351 min × $0.015 ≈ **$5.27/month** (≈ $0.18 per episode).

### Gaps
- There is no official per-minute figure on the current pricing page.
- I found no measured Bengali quality data for OpenAI voices.

## Cartesia (Sonic)

### Takeaway
Cartesia's current model, Sonic 3.6, lists Bengali (`bn`) among its 44 languages. Billing is 1 credit per character. The 214,500 chars/month need the **Startup plan ($49/month, 1.25M credits)**, because Pro's 100k credits is too small. Commercial use requires a paid plan.

### Cited Findings
- Sonic 3.6 "speaks 44 languages", including Bengali (`bn`), Hindi, Tamil, Telugu, Urdu and Odia. Older models (sonic-3, sonic-2, turbo) are documented separately. — [Cartesia docs, latest TTS models](https://docs.cartesia.ai/build-with-cartesia/tts-models/latest)
- Plans:

  | Plan | Price | Credits/month |
  |---|---|---|
  | Free | $0 | 20k |
  | Pro | $5 | 100k |
  | Startup | $49 | 1.25M |
  | Scale | $299 | 8M |
  | Enterprise | Custom | Custom |

  One TTS character costs 1 credit, and one minute of audio is about 750 credits. — [Cartesia pricing](https://cartesia.ai/pricing)
- The Free plan has no commercial use. Pro and higher include a commercial licence. — [Cartesia pricing](https://cartesia.ai/pricing)

### Inferences
- Per month, the bill is the **$49 Startup plan** (214,500 credits used of 1.25M).
- The effective rate is $49 / 1.25M = $39.2/1M. Used fully, that is 214,500 × 39.2e-6 ≈ $8.41 of credit, but you pay the full $49. Per episode: $49 / 30 ≈ **$1.63**.
- Without re-takes (165k credits), Pro would still be too small.
- Two caveats:
  - The "750 credits/min" heuristic is for English. Bengali chars per minute here is about 5,500 / 9 ≈ 611 chars/min.
  - Whether Cartesia counts Bengali by Unicode code point or by grapheme is unverified.

### Gaps
- I didn't find Bengali voice names or whether native Bengali voices exist (versus multilingual voices or a "localized accent").
- I didn't find overage pricing on Pro.
- I found no independent Bengali quality evaluation.

## Murf AI

### Takeaway
Murf supports "Bangla – India" (bn-IN) in its API on its Falcon and Gen2 models. The voice library lists 10 bn-IN Falcon 2.1 voices. The API is the cheapest Bengali option found: **Falcon $0.01 per 1k chars ($10/1M)** and Gen3 $0.03 per 1k chars. Paid plans include commercial rights.

### Cited Findings
- The API language list includes "Bangla – India" for both Falcon and Gen2, each covering 39 languages and dialects. — [Murf help: API languages](https://help.murf.ai/murf-api-languages)
- There are 10 bn-IN voices on Falcon 2.1: Anisha, Chirag, Debarati, Jaya, Neeta, Poonam, Pranav, Rachna, Sourav and Subhankar. The source gives no genders. Gen3 Bengali availability is unconfirmed because the page was truncated. — [Murf API voice library](https://murf.ai/api/docs/voices-styles/voice-library.md)
- Murf's Bengali page claims the voices are trained on "both Bangladeshi and Indian Bengali dialects" and that "The Murf API supports all Bengali voices". The same page quotes "Falcon at $0.01 per minute", which conflicts with $0.01 per 1k chars on the pricing page. — [Murf Bengali TTS page](https://murf.ai/text-to-speech-voices/bengali)
- API pricing: pay-as-you-go is **$0.01 per 1,000 chars for Falcon TTS** and **$0.03 per 1,000 chars for Gen3 TTS**, with $10 of free API credits as a trial. — [Murf pricing](https://murf.ai/pricing)
- Studio plans:
  - Free: 10 min of generation, no commercial rights.
  - Creator: $19/month, or $228/yr, with 24 h of generation a year.
  - Business: $66/month, or $792/yr, with 96 h a year.
  - Enterprise: unlimited.
  - "All paid plans offer commercial rights". The Business License is in Business and Enterprise, not Creator. Broadcast rights are an Enterprise add-on.

  Source: [Murf pricing](https://murf.ai/pricing)

### Inferences
- API on Falcon at $10/1M:
  - Per episode: 7,150 × $10/1M = **$0.072**.
  - Per month: 214,500 × $10/1M = **$2.15**.
  - The $10 free credit covers about 4.7 months.
- API on Gen3 at $30/1M:
  - Per episode: 7,150 × 30e-6 = **$0.21**.
  - Per month: **$6.44**.
- Studio:
  - Creator gives 24 h/yr = 120 min/month, which is less than the 351 min needed.
  - Business gives 96 h/yr = 480 min/month, which is enough, so **$66/month** (≈ $2.20 per episode).
  - Monthly pricing assumes the yearly hours are usable on monthly billing, which is unverified.
- If the "$0.01 per minute" claim were right instead, the cost would be 351 × $0.01 = $3.51/month. Either way it is cheap.

### Gaps
- No bn-BD voices are confirmed.
- Genders and quality of the voices are unknown.
- The per-minute vs per-1k-char conflict on Murf's own pages is unresolved.

## PlayHT (Play.ai)

### Takeaway
PlayHT is no longer available. Meta acquired it in July 2025, the API wound down in late July 2025, and the platform reportedly closed on 31 Dec 2025.

### Cited Findings
- Meta acquired PlayHT/PlayAI, about July 2025. API requests reportedly stopped around 26 July 2025, and full shutdown and data deletion were reported for 31 Dec 2025. These are third-party and vendor-competitor sources whose dates partly conflict. — [Murf transition guide](https://murf.ai/blog/play-ai-transition-guide); [AudioStack deprecation notice, 30 Jul 2025](https://docs.audiostack.ai/v1.0/changelog/30th-july-2025-playht-deprecation-notice); [Stork.ai summary](https://www.stork.ai/blog/playht-alternatives-2026.md)

### Inferences
- PlayHT drops out of the comparison.

### Gaps
- I found no PlayHT or Meta primary notice giving the final date.

## Hume (Octave TTS)

### Takeaway
Hume sunset its Octave TTS and EVI APIs. Access ended **13 November 2026**, and Hume now focuses on an Audio Decisions (audio analysis) API.

### Cited Findings
- Hume's sunset notice is dated 2 Oct 2026: access ended 13 Nov 2026 at 12:01 a.m. EST, and account data is deleted afterward. — [Stork.ai citing Hume changelog (archived)](https://www.stork.ai/blog/playht-alternatives-2026.md); [Fish Audio Hume-alternative page](https://fish.audio/hume-tts-alternative); [Hume blog](https://hume.ai/blog/octave-2-launch)
- Hume's current pricing page doesn't cover Octave at all. — [Hume pricing](https://www.hume.ai/pricing)
- LMNT has also shut down: its homepage says "LMNT has shut down". — [Stork.ai](https://www.stork.ai/blog/playht-alternatives-2026.md)

### Inferences
- Hume drops out of the comparison.

### Gaps
- I didn't read the Hume changelog directly; the claim comes via an archived copy cited by third parties.

## Other providers (Fish Audio, MiniMax, Narakeet, Speechify, Resemble)

### Takeaway
- **MiniMax** (speech-2.6/2.8) does not support Bengali. Its 40 languages include Hindi and Tamil only.
- **Fish Audio** bills per UTF-8 byte. Bengali uses 3 bytes per letter, which roughly triples the effective cost, and Bengali support is unconfirmed.
- **Narakeet, Speechify API and Resemble** were not verified within this research budget.

### Cited Findings
- MiniMax: the 40 supported languages "include Hindi and Tamil, but not Bengali". Chinese characters count as 2 characters. — [MiniMax T2A async guide](https://platform.minimax.io/docs/guides/speech-t2a-async.md)
- MiniMax pay-as-you-go prices are $60/1M chars for speech-2.6-turbo and $100/1M for speech-2.6-hd. These are quoted via search snippets of the official page, which returned 404 when fetched. — [MiniMax PAYG (search result)](https://platform.minimax.io/docs/guides/pricing-payg)
- Fish Audio TTS costs per 1M UTF-8 bytes:
  - s3-pro (recommended): $15.00. A free s3-pro-free tier exists for testing.
  - drama-3: $50.
  - s2.1-pro and s2-pro: $15.
  - s1: $15; it retires 31 Dec 2026.

  CJK characters are 3 bytes. Source: [Fish Audio pricing & rate limits](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)
- Fish Audio plans: Free is $0 and non-commercial. Plus is $11/month ("Commercial use allowed"), Pro is $75/month and Max is $749/month. The API is billed pay-as-you-go separately. — [Fish Audio pricing](https://fish.audio/pricing)

### Inferences
- Fish Audio cost, if Bengali works. Bengali script (U+0980–U+09FF) is 3 bytes per code point in UTF-8; spaces and punctuation are 1 byte, so 3 is an upper bound.
  - Per episode: 7,150 × 3 × $15/1M ≈ **$0.32**.
  - Per month: 214,500 × 3 × $15/1M ≈ **$9.65**.
  - Combining marks (vowel signs, hasanta) are separate code points, so the true count of code points may exceed the "character" count used here.
- MiniMax and Polly drop out (no Bengali).

### Gaps
- Fish Audio Bengali support and quality are unconfirmed.
- I did not research Narakeet: its Bengali page URL returned 404.
- Speechify API and Resemble AI Bengali support and pricing were not researched. Treat them as open.
- ElevenLabs and Google Cloud TTS are presumably covered by other researchers. They are not in these notes.

## Summary: monthly cost for 214,500 chars (30 episodes plus 30% re-takes)

### Takeaway
Among live providers with confirmed Bengali, the options rank as follows:
1. **Azure F0**: $0. Paid S0 is $3.22.
2. **Murf API Falcon**: $2.15. Gen3 is $6.44.
3. **Cartesia**: $49 plan minimum.
4. **Murf Studio Business**: $66.

OpenAI is cheap but unsupported for Bengali and shuts down on 6 Jan 2027. Polly and MiniMax lack Bengali. PlayHT, Hume and LMNT are shut down.

### Cited Findings
- All prices come from the cited sections above: [Azure Retail Prices API](https://prices.azure.com/api/retail/prices), [Murf pricing](https://murf.ai/pricing), [Cartesia pricing](https://cartesia.ai/pricing), [OpenAI pricing](https://developers.openai.com/api/docs/pricing), [Fish Audio pricing](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)

### Inferences

| Provider / tier | Bengali? | Rate | Per episode (7,150 ch) | Per month (214,500 ch) |
|---|---|---|---|---|
| Azure Neural, F0 | Yes, 4 voices | 0.5M free/month | $0 | **$0** |
| Azure Neural, S0 | Yes | $15/1M | $0.107 | **$3.22** |
| Murf API Falcon | Yes, bn-IN, 10 voices | $10/1M | $0.072 | **$2.15** |
| Murf API Gen3 | Unconfirmed for Gen3 | $30/1M | $0.21 | **$6.44** |
| Murf Studio Business | Yes | $66/month, 480 min | $2.20 | **$66** |
| Cartesia Startup | Yes (Sonic 3.6) | $49/month, 1.25M credits | $1.63 | **$49** |
| Fish Audio s3-pro | Unconfirmed | $15/1M bytes × ~3 | ~$0.32 | **~$9.65** |
| OpenAI tts-1 / tts-1-hd | Not supported; EOL 6 Jan 2027 | $15 / $30 per 1M | $0.107 / $0.215 | $3.22 / $6.44 |
| OpenAI gpt-4o-mini-tts | Not supported; EOL 6 Jan 2027 | ~$0.015/min (unverified) | ~$0.18 | ~$5.27 |
| Amazon Polly | No | n/a | n/a | n/a |
| MiniMax | No | n/a | n/a | n/a |
| PlayHT / Hume / LMNT | Shut down | n/a | n/a | n/a |

Formulas:
- Per-character pricing: monthly = 5,500 × 1.3 × 30 × (price per 1M ÷ 1,000,000).
- Subscription plans: monthly = plan price, provided the allowance is at least the usage.

### Gaps
- I found no side-by-side Bengali quality benchmark across these providers. Listening tests are recommended before choosing.
