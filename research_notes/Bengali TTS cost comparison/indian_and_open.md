# Indian-language and open-source Bengali TTS options, USD-INR and GST (as of 18 December 2026)

Workload assumed throughout: 5,500 Bengali characters (about 9 minutes) per episode, 30 episodes a month, plus 30% re-takes.
- Characters per episode including re-takes = 5,500 x 1.3 = **7,150**
- Characters per month = 5,500 x 30 x 1.3 = **214,500**
- FX rate used: **1 USD = Rs 92.30** (Bank of England rate for 17 Dec 2026 was 92.2975; see the FX section)

## Sarvam AI Bulbul: versions, Bengali speakers, price, free credits, terms

### Takeaway
Sarvam's current model is **Bulbul V4 Flash at Rs 20 per 10K characters**. The older Bulbul V3 (still the API default) is **Rs 30 per 10K characters**. Both support Bengali (bn-IN). New accounts get Rs 100 of free credit. On the base list price, a full month (214,500 characters) costs about **Rs 429 on V4 Flash or Rs 644 on V3, before GST**.

### Cited Findings
- Pay-as-you-go prices per 10K characters (converted from the page's per-1K figures): Bulbul V4 Flash Rs 20.00 (Pro Rs 18.50, Growth Rs 17.00, Business Rs 16.00); Bulbul V3 Rs 30.00 (Pro Rs 28.50, Growth Rs 27.00, Business Rs 26.00); voice cloning Rs 20.00 — [Sarvam API pricing](https://www.sarvam.ai/api-pricing)
- Monthly plans: Pay as you go Rs 0/month; Pro Rs 9,999; Growth Rs 49,999; Business Rs 1,99,999; Enterprise custom. The monthly fee on paid plans comes back in full as credits — [Sarvam API pricing](https://www.sarvam.ai/api-pricing)
- Free credit: "You'll receive ₹100 worth of free credits on signup" — [Sarvam API pricing](https://www.sarvam.ai/api-pricing)
- V4 Flash is a one-third cut from V3's Rs 30 — [Analytics India Magazine](https://analyticsindiamag.com/ai-news/sarvam-ai-launches-bulbul-v4-flash-for-real-time-speech-in-11-indian-languages)
- `bulbul:v4-flash` is described as "Latest, recommended for new integrations"; `bulbul:v3` is the API default when no model is given — [Sarvam docs, Bulbul](https://docs.sarvam.ai/api/models/bulbul)
- Languages: 11 (10 Indian languages plus English), including bn-IN. V3 has 37 named speakers. V4 Flash has "200+ persona voices", with dedicated Bengali personas — [Sarvam docs](https://docs.sarvam.ai/api/models/bulbul)
- Per-request limits: REST 2,500 characters; HTTP stream 3,500; WebSocket 2,500 per message. REST output from 8 to 48 kHz, default 22,050 Hz. Docs warn that romanised input "significantly reduces output quality", so use Bengali script — [Sarvam docs](https://docs.sarvam.ai/api/models/bulbul)
- An earlier promotion gave unlimited Bulbul V3 API access through 28 Feb 2026 (now expired) — [YourStory](https://yourstory.com/ai-story/sarvam-ai-bulbul-v3)
- A third-party comparison dated Aug 2026 lists Bulbul V3 at Rs 3,000 per million characters (about $34), against roughly $50 per million effective for ElevenLabs Flash v2.5 and about $100 for Eleven v3 — [invideo blog, Aug 2026](https://invideo.io/blog/ai-voice-model-pricing/)

### Cost calculations (verified list prices; arithmetic is mine)
Formula: cost = characters / 10,000 x price per 10K.

| Model (PAYG) | Per episode, no re-takes (5,500 ch) | Per episode with 30% re-takes (7,150 ch) | Per month (214,500 ch) | Per month + 18% GST (estimate) | Per month in USD @92.30 (pre-GST) |
|---|---|---|---|---|---|
| Bulbul V4 Flash, Rs 20/10K | 0.55 x 20 = Rs 11.00 | 0.715 x 20 = Rs 14.30 | 21.45 x 20 = **Rs 429.00** | Rs 506.22 | $4.65 |
| Bulbul V3, Rs 30/10K | 0.55 x 30 = Rs 16.50 | 0.715 x 30 = Rs 21.45 | 21.45 x 30 = **Rs 643.50** | Rs 759.33 | $6.97 |

- The Rs 100 free credit covers 50,000 characters on V4 Flash (about 7 episodes with re-takes) or about 33,300 characters on V3 (about 4.7 episodes).
- A 5,500-character episode needs at least 3 REST calls (2,500-character limit), so the script has to be split into chunks.
- The Pro plan (Rs 9,999/month) is far above this workload's needs. Pay as you go is the right tier.

### Inferences
- Sarvam is an Indian supplier, so domestic GST at 18% would normally be added to the invoice. The pricing page I read does not say whether its prices include GST. The "+18%" column is an estimate.
- At this volume, Sarvam V4 Flash is roughly an order of magnitude cheaper per character than the effective ElevenLabs rates in the invideo comparison.

### Gaps
- I did not find independent Bengali-specific quality benchmarks (MOS or native-listener scores) for Bulbul V3 or V4 Flash.
- I did not verify Sarvam's commercial or ToS terms (output ownership, use in monetised content). The pricing page implies normal commercial API use but does not spell it out.
- I could not confirm whether prices are GST-inclusive.
- Bulbul v2 is no longer documented on the models page, so it appears to be superseded.

## Other Indian providers: Smallest.ai, Gnani, Reverie, Bhashini, CoRover/BharatGPT, Murf

### Takeaway
None of these publishes a clearly Bengali-specific TTS rate. Smallest.ai's pricing page shows very low per-character prices, but the unit is uncertain and Bengali support for its current Lightning v3.1 model is unconfirmed. Reverie and Gnani are enterprise, quote-only. Murf's API starts at about $0.01 to $0.03 per 1K characters, but Bengali support on the API is not confirmed. I found no official Bhashini page with free Bengali TTS and commercial terms.

### Cited Findings
- **Smallest.ai:** pricing page shows Lightning V3.1 at about $0.175 and V3.1 Pro at about $0.195. My fetch tool read these as per 10K characters, but the unit is ambiguous. Plans are Pay as you go and Enterprise. PAYG cap is 450M characters a month. No free TTS tier is described. The page says "Auto detect and switch between 14+ languages" without listing them — [Smallest.ai pricing](https://smallest.ai/pricing)
- A third-party directory lists Lightning V3.1 at "$0.18" and Pro at "$0.20" with no clear unit — [apis.io](https://apis.io/plans/smallest-ai/smallest-ai-plans-pricing/)
- Smallest's older docs list Bengali for lightning-v2 (16 languages, with voice cloning). Developer docs say v2 is deprecated in favour of Lightning v3.1 — [Smallest docs v3.0.1](https://docs.smallest.ai/waves/v-3-0-1/documentation/getting-started/models)
- Smallest's SEO page claims a free plan with 30 minutes of Bengali TTS a month. This is not corroborated on the pricing page — [Smallest resource page](https://smallest.ai/resource/bengali-text-to-speech-online)
- **Reverie:** its TTS API covers 11 official Indian languages, with no public rate — [Reverie TTS API](https://reverieinc.com/products/text-to-speech-api). A comparison says Reverie pricing is custom-quoted enterprise pricing with no public pay-as-you-go rate — [CallMissed](https://www.callmissed.com/blog/best-voice-ai-apis-indian-languages-2026)
- **Murf:** API is usage-based "from $0.03 per 1,000 characters"; Falcon API listed at $0.01 per 1,000 characters (third-party sources). Murf's Bengali page is a free web preview, and downloads need a Studio login — [Smallest blog on Murf pricing](https://smallest.ai/blog/murf-ai-pricing-plans-cost-what-you-get-in-2026); [Costbench](https://costbench.com/compare/murf-api-vs-playht/); [Murf Bengali](https://murf.ai/text-to-speech/bengali)
- **Bhashini:** AI4Bharat says it has open-sourced its TTS models (13 languages) on the Bhashini platform — [AI4Bharat](https://ai4bharat.iitm.ac.in/?p=1150). Aggregators claim TDIL TTS resources are CC-BY 4.0 and usable commercially, but that is a secondary claim — [TechBloat](https://www.techbloat.com/software/tdil-text-to-speech-api/)

### Cost estimates (unverified units; treat as indicative)
| Option | Assumed rate | Per month (214,500 ch) | INR @92.30 |
|---|---|---|---|
| Smallest Lightning V3.1, if $0.175 per 10K | 21.45 x $0.175 | $3.75 | about Rs 346 |
| Smallest Lightning V3.1 Pro, if $0.195 per 10K | 21.45 x $0.195 | $4.18 | about Rs 386 |
| Murf API, $0.03 per 1K | 214.5 x $0.03 | $6.44 | about Rs 594 |
| Murf Falcon, $0.01 per 1K | 214.5 x $0.01 | $2.15 | about Rs 198 |

Add 18% GST (IGST if the supplier is foreign) on top of each figure.

### Inferences
- Smallest's numbers look implausibly low if the unit is really "per 10K". It could instead be per 1K characters, which would make the costs 10x higher (about $37.5 a month). Check this in the Smallest console before relying on it.
- For a solo creator at about 215K characters a month, Sarvam is the only Indian vendor in this set with clear, public, self-serve Bengali pricing.

### Gaps
- **Gnani:** I found no TTS pricing or Bengali TTS documentation.
- **CoRover/BharatGPT:** not researched within this session's search budget. No data.
- **Bhashini:** I did not find an official API terms page confirming that its TTS is free or allowed for commercial use.
- I found no Bengali quality comparisons for Smallest, Reverie or Murf.

## Open models: licence, Bengali quality, hardware, free-GPU feasibility

### Takeaway
The best commercially usable open options for Bengali are **AI4Bharat Indic Parler-TTS (Apache 2.0, 6 Bengali speakers)**, **Maya Research maya2-native (Apache 2.0, Bengali included, needs about 9-12 GB VRAM)** and **AI4Bharat IndicF5 (MIT, voice cloning only, with permission)**. **Meta MMS-TTS ben is non-commercial (CC-BY-NC 4.0)**, so it does not suit a monetised channel.

### Cited Findings
- **Indic Parler-TTS** — [HF card](https://huggingface.co/ai4bharat/indic-parler-tts)
  - Apache 2.0 ("permissively licensed"); the repo is gated behind accepting its conditions.
  - About 0.9B parameters.
  - Trained on 140.04 h of Bengali. Six Bengali speakers (Arjun, Aditi, Tapan, Rashmi, Arnav, Riya); Arjun and Aditi recommended.
  - Bengali native-speaker score 77.41% (pretrained) and 86.16% (fine-tuned), described as "smooth intonation".
  - Runs on GPU or CPU; no VRAM figure given.
- **maya2-native (Maya Research)**, released 25 Oct 2026 — [HF card](https://huggingface.co/maya-research/maya2-native)
  - Weights and inference code are Apache-2.0. Upstream parts keep their own licences: Qwen3-1.7B-Base (Apache-2.0), Kyutai Mimi (CC-BY-4.0), ECAPA-TDNN (Apache-2.0). The FAQ says self-hosting needs no Maya API key.
  - Bengali (`bn`) is one of 11 Indian languages plus English. 20 built-in voices, plus zero-shot cloning.
  - Size: about 2.5B unique parameters (the metadata says 3B).
  - Needs an NVIDIA GPU with a CUDA 12.8 driver. About 7.7 GB steady and 9.2 GB peak VRAM for one stream; 12 GB or more recommended. CPU and Apple MPS are not supported.
  - The repo and package still use "maya3" names. "Maya3" is the same model, not a separate release — [aifilms blog](https://studio.aifilms.ai/blog/maya-2-native-open-source-indic-voice-cloning-tts); [AlphaSignal](https://alphasignal.ai/news/maya-research-drops-maya-2-native-a-free-12-language-voice-ai)
- **IndicF5 (AI4Bharat)** — [HF card](https://huggingface.co/ai4bharat/IndicF5)
  - MIT licence. Covers 11 languages, including Bengali. About 0.4B parameters, 24 kHz output.
  - Needs a reference audio clip plus its transcript. The terms say "only clone voices for which you have explicit permission".
  - Trained on about 1,417 h (Rasa, IndicTTS, LIMMITS, IndicVoices-R). Gated, needs `trust_remote_code`.
  - The card says a newer "Indic-Speak" model covers 22 languages and is recommended.
- **AI4Bharat Indic-TTS (FastPitch + HiFi-GAN)** — [GitHub](https://github.com/AI4Bharat/Indic-TTS)
  - The repo is MIT. The weights licence is not stated on the README.
  - Supports Bengali among 13 languages. Monolingual models trained on male and female voices, built on Coqui TTS.
- **Meta MMS-TTS ben** — [HF card](https://huggingface.co/facebook/mms-tts-ben)
  - CC-BY-NC 4.0, so no commercial use.
  - VITS model with about 36M parameters; output is non-deterministic unless the seed is fixed. No quality metrics published.
- **SYSPIN:** a SpireLab Syspin API server exists on Hugging Face — [HF](https://huggingface.co/SpireLab/Syspin_Hackathon_api_server). I did not verify its licence or Bengali coverage.

### Inferences (not verified this session)
- **Coqui XTTS-v2:** to my knowledge its official 17-language list does not include Bengali. Its licence is the Coqui Public Model License (non-commercial), and Coqui the company shut down in early 2024. Treat it as unsuitable unless someone confirms a Bengali fine-tune with a clear licence.
- **Fish Speech, CosyVoice and community F5-TTS Bengali fine-tunes:** not checked this session. Licences vary (some Fish Speech releases are CC-BY-NC), so each checkpoint's licence field would need checking.
- **Free-GPU feasibility:** Kaggle typically gives about 30 GPU-hours a week on T4 (16 GB) or P100, and Colab's free tier gives a T4 (about 15 GB), but these quotas were not verified in this session.
  - Indic Parler-TTS (0.9B) and IndicF5 (0.4B) should fit easily on a T4.
  - maya2-native's 9.2 GB peak fits within 16 GB. Whether Kaggle or Colab images have a driver supporting CUDA 12.8 was not verified, and this could block it.
  - Generating about 9 minutes of audio a day (about 12 minutes with re-takes) is likely well within a free weekly GPU quota, even if inference is several times slower than real time. This is an estimate.
- **Direct cost:** open models cost Rs 0 in licence or usage fees. The real costs are setup time, chunking of long text, a quality-control pass, and the risk that free GPU sessions are interrupted.

### Gaps
- I found no head-to-head Bengali listening test comparing the open models with Sarvam, Google or ElevenLabs.
- The Indic-TTS weights licence and the SYSPIN licence are unconfirmed.
- I found no measured real-time factor on a T4 for any of these models.

## USD-INR rate (December 2026) and GST on foreign digital services

### Takeaway
USD-INR was **about 92.0 to 93.0 through December 2026**, with **92.2975 on 17 Dec 2026** (Bank of England). An Indian individual without a GSTIN buying from a foreign online-service provider is a B2C OIDAR customer. Since 1 Oct 2023 the foreign supplier must charge **18% IGST**. Google Cloud in India bills through Google Cloud India Pvt Ltd and charges 18% IGST, or 9% CGST plus 9% SGST if the bill-to address is in Haryana.

### Cited Findings
- Daily USD-INR for 1-17 Dec 2026 (Bank of England, 4pm London): 1 Dec 92.5050; 4 Dec 92.9750; 10 Dec 92.7584; 15 Dec 91.9950; 17 Dec 92.2975. The average for 2026 to date is 93.9783 — [Pound Sterling Live / BoE data](https://www.poundsterlinglive.com/data/currencies/usd-pairs/USDINR-exchange-rate/history/2026)
- Sales to an Indian individual without a relevant GST registration count as B2C OIDAR, and the foreign provider charges 18% IGST — [IndiaFilings](https://www.indiafilings.com/gst/cross-border-digital-services-oidar); [India Briefing](https://india-briefing.com/news/tax-digital-services-oidar-in-india-gst-applicability-and-compliance-22465.html)
- The exemption that let foreign OIDAR providers skip GST on supplies to individuals ended on 1 Oct 2023 — [Business Standard](https://www.business-standard.com/companies/news/google-facebook-x-edtech-cos-likely-to-pay-up-to-18-igst-from-october-1-123092800308_1.html)
- Google: "Google Cloud Platform (GCP) purchases made in India are serviced out of Google Cloud India Private Limited." CGST 9% plus SGST 9% applies when the bill-to state matches (Haryana); otherwise IGST 18%. Individual accounts are charged integrated tax when no GSTIN is provided — [Google Payments help](https://support.google.com/paymentscenter/answer/7398224?hl=en-IN)
- ElevenLabs lets Indian customers pay in INR (the option appears automatically at checkout). The page does not mention tax — [ElevenLabs help](https://elevenlabs.io/docs/help-center/account/payment-billing/can-i-pay-for-my-eleven-labs-subscription-in-inr.md)

### Inferences
- For comparisons, use **Rs 92.30 per USD**, and allow about plus or minus 1% because December's range was 92.0 to 93.0. Card payments in USD also usually carry a bank forex markup (often around 1-3.5%) on top of the rate. That markup is not verified here.
- Add 18% to every paid option for an individual buyer: IGST for foreign suppliers such as ElevenLabs or Google, and domestic GST for Sarvam, which is likely but not verified to be exclusive of list price.

### Gaps
- No official ElevenLabs page confirms that it charges 18% GST to Indian customers. This is very likely under the OIDAR rules but undocumented.
- I did not read the CBIC primary notification text; the OIDAR rule above comes from secondary tax guides and the Business Standard report.
- The 18 Dec 2026 RBI reference rate was not retrieved.
