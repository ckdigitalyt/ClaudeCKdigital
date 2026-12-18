# ElevenLabs pricing and Bengali support (as of 18 December 2026)

Workload assumed throughout: 5,500 Bengali chars/episode x 30 episodes = **165,000 chars/month**; +30% re-takes = 165,000 x 1.3 = **214,500 chars/month**.

Important context: since these research questions were written, ElevenLabs has launched **Eleven v4 / v4 Turbo** (28 Sep 2026). v3 is now called "previous generation", and **Multilingual v2, Flash v2.5 and Turbo v2.5 do not support Bengali**. Only v3, v3 Conversational, v4 and v4 Turbo support Bengali.

## 1. Plans: price, credits, licence, API, overage, rollover

### Takeaway
The plans are Starter $6, Creator $22, Pro $99, Scale $299 and Business $990 per month (annual = "2 months free"), with 30k / 121k / 600k / 1.8M / 6M credits. Paid plans carry a commercial licence. Unused credits roll over for up to two months. Overage is no longer a fixed per-1,000-credit fee on new self-serve plans: it is now prepaid **Pay As You Go (PAYG)** at a "plan-specific rate", and ElevenLabs publishes no per-1,000-credit figure for it.

### Cited Findings
- Plan table from elevenlabs.io/pricing (Dec 2026) — [ElevenLabs Pricing](https://elevenlabs.io/pricing):
  | Plan | Monthly | Annual (effective/mo) | Credits/mo | Commercial licence | Extra TTS minute (approx.) |
  |---|---|---|---|---|---|
  | Free | $0 | – | 10k | Not included (Starter's list "adds Commercial License") | ~$0.36 |
  | Starter | $6 ($1 first month, offer "Ends December 29") | $60/yr ($5) | 30k | Yes | ~$0.20 |
  | Creator | $22 ($11 first month) | $220/yr ($18.33) | 121k | Yes | ~$0.18 |
  | Pro | $99 | $990/yr ($82.50) | 600k | Yes | ~$0.17 |
  | Scale | $299 | $2,990/yr ($249.17) | 1.8M | Yes | ~$0.17 |
  | Business | $990 | $9,900/yr ($825) | 6M | Yes | ~$0.17 |
  | Enterprise | Custom | Custom | Custom | Custom | – |
- Rollover: on paid plans, unused credits roll over for up to two months, up to 2x your quota, and the balance is capped at 3x. Rollover ends on downgrade or cancellation — [ElevenLabs Pricing](https://elevenlabs.io/pricing); "Unused subscription credits can roll over for up to two months' worth", and downgrading or cancelling forfeits them — [Billing docs](https://elevenlabs.io/docs/overview/administration/billing)
- API access: the API pricing page lists included API characters for every tier, including Free, Starter and Creator — [API Pricing](https://elevenlabs.io/pricing/api). The main pricing page states API access explicitly only from Pro up (for Image & Video) — [ElevenLabs Pricing](https://elevenlabs.io/pricing). **Minor conflict/ambiguity.** TTS API access appears to be available on all tiers.
- Overage: "Usage based billing is a legacy feature, and is not available on new self-serve subscriptions." Under it, the price "for each additional 1,000 credits" was plan-dependent and "displayed when you enable usage based billing". No figures are published — [Help center: price for usage-based billing](https://elevenlabs.io/docs/help-center/account/general/what-is-the-price-for-usage-based-billing.md)
- PAYG replaces overage for self-serve plans. The balance is "stored as a dollar value, not a fixed number of credits". "Each plan has its own credit-to-dollar rate." API usage gets lower rates than UI usage, but no figures are given. Minimum top-up is $5 / ₹500. Credits expire 12 months after purchase. Auto top-up defaults to $20 / ₹2,000 at a $10 / ₹1,000 threshold. Subscription credits are used first. Top-ups are non-refundable — [Pay As You Go docs](https://elevenlabs.io/docs/overview/administration/pay-as-you-go)
- "Self-serve plans can buy pay-as-you-go credits, which convert at your plan's rate and expire 12 months after purchase" — [API Pricing FAQ](https://elevenlabs.io/pricing/api)
- Third-party (non-official, illustrative) overage figures: Creator $0.24/1K, Pro $0.15/1K — [Dodo Payments billing deconstruction](https://docs.dodopayments.com/developer-resources/billing-deconstructions/elevenlabs). The page describes these as an illustrative model and uses old credit quotas (100k/500k), so do not rely on them.

### Inferences
- The "extra minute" prices on the pricing page are the only published proxy for UI overage. At about 1,000 chars per minute of audio (ElevenLabs equates 5,000 chars to about 5 min), Creator UI overage works out to roughly **$0.18 per 1,000 credits**. This is an inference, not an official per-1K rate.

### Gaps
- No official per-1,000-credit PAYG/overage price per plan is published for UI usage. It is visible only inside the account's Subscription page.

## 2. Credits per character and API per-1K prices by model

### Takeaway
On the website/UI, every model costs **1 credit per character**. On the API, v4, v3 and Multilingual v2 cost 1 credit/char and Flash, Turbo, v4 Turbo and v3 Conversational cost 0.5. API list prices are **$0.08 per 1K chars** (v4, v3, Multilingual v2) and **$0.04 per 1K** (v4 Turbo, Flash/Turbo), "the same on every plan".

### Cited Findings
- "Every model costs 1 credit per character" on the website. On the API, "Eleven v4, v3, and Multilingual v2 cost 1 credit per character. Turbo, Flash, and v3 Conversational cost 0.5" — [ElevenLabs Pricing](https://elevenlabs.io/pricing)
- Price per 1K characters: Eleven v4 $0.08, Eleven v3 $0.08, Multilingual v2 $0.08, v4 Turbo $0.04, Flash/Turbo $0.04. "Dollar prices are the same on every plan." "Prices exclude all taxes, levies and duties." — [API Pricing](https://elevenlabs.io/pricing/api)
- Included API characters per plan (v3/v4/Multilingual v2 // Flash/Turbo): Free 10k // 20k; Starter 75k // 150k; Creator 275k // 550k; Pro 1,238,000 // 2,475,000; Scale 3,738,000 // 7,475,000; Business 12,375,000 // 24,750,000 — [API Pricing](https://elevenlabs.io/pricing/api)
- Max request size: v4 and Multilingual v2 10,000 chars, v3 5,000, Flash/Turbo 40,000 — [API Pricing](https://elevenlabs.io/pricing/api). The models doc gives v4 a 100,000-char limit — [Models docs](https://elevenlabs.io/docs/overview/models). **Conflict** on v4's limit.
- "Self-serve plans deduct credits at a plan-specific rate" — [API Pricing FAQ](https://elevenlabs.io/pricing/api)
- v4 launch pricing was $80 per million chars (v4) and $40 (Turbo), with a temporary discount to $22 / $11 that ran through October 12 (expired) — [TechCrunch, 28 Sep 2026](https://techcrunch.com/2026/09/28/elevenlabs-new-v4-speech-model-supports-more-expression-control-and-90-languages/)

### Inferences
- **Key conflict:** Creator's 121k credits at 1 credit/char would be 121k v3 chars, yet the API page says Creator includes 275k v3 chars. The API page's figures equal plan price / $0.08 ($22 / $0.08 = 275,000; $99 / $0.08 = 1,237,500; $6 / $0.08 = 75,000). This suggests API calls draw down credits more cheaply than UI generations, per the "plan-specific rate" FAQ line. The result: generating via the **API is about 2.3x cheaper per character than the website UI** on Creator. Verify with a small test on the account before committing.
- Turbo v2.5 is deprecated ("outclassed by Flash") — [Models docs](https://elevenlabs.io/docs/overview/models). It is irrelevant here anyway because it lacks Bengali.

### Gaps
- No official statement on how many credits an API v3/v4 character consumes on Creator specifically, as opposed to the dollar-equivalent framing.

## 3. Which models support Bengali; v3 status

### Takeaway
Bengali (bn) is supported by **Eleven v4, v4 Turbo, v3 and v3 Conversational only**. It is not supported by Multilingual v2 (29 languages), Flash v2.5 (32) or Turbo v2.5. v3 has been GA since 2 Feb 2026 and is now labelled "previous generation". v4 (GA, 28 Sep 2026) is the flagship.

### Cited Findings
- v3: Bengali (bn) listed among its 70+ languages; 5,000-char limit; "our previous generation speech synthesis model". v4 (`eleven_v4`): Bengali in its 90+ list, 100,000-char limit, "state of the art". v4 Turbo: Bengali yes. Multilingual v2: 29 languages, no Bengali. Flash v2.5: 32 languages, no Bengali. Turbo v2.5: no Bengali, deprecated — [Models docs](https://elevenlabs.io/docs/overview/models)
- "Eleven v3 is now out of Alpha and generally available" (published 2 Feb 2026). It reports an error rate drop from 15.3% to 4.9% on numbers and symbols, and users preferred it over the alpha 72% of the time — [ElevenLabs blog](https://elevenlabs.io/blog/eleven-v3-is-now-generally-available)
- "Eleven v4 and Eleven v4 Turbo are now available" (changelog 28 Sep 2026); 90+ languages — [Changelog](https://elevenlabs.io/docs/changelog/2026/9/28). Both are available in ElevenAgents, ElevenCreative and the API — [TechCrunch](https://techcrunch.com/2026/09/28/elevenlabs-new-v4-speech-model-supports-more-expression-control-and-90-languages/)
- **Conflict:** the Bengali TTS landing page's FAQ says its Bengali TTS uses "Eleven Multilingual" — [Bengali TTS page](https://elevenlabs.io/text-to-speech/bengali). The models doc excludes Bengali from Multilingual v2. The landing page appears stale; trust the models doc.

### Gaps
- The docs give no alpha/beta/GA label for v4. The launch coverage treats it as generally available.

## 4. Bengali voices and quality notes

### Takeaway
No Bengali-specific voice count is published (the library has "17,000+ voices" overall). Independent evidence on Bengali quality is thin. One vendor benchmark rates ElevenLabs Bengali MOS 4.0, second to Sarvam Bulbul, and says it is weaker on Bangladeshi Bengali. Users report v3 hallucinating or repeating words, but these reports are not Bengali-specific.

### Cited Findings
- The Bengali page says "Explore 17,000+ voices" with no Bengali count. It features generic multilingual voices (Alice, Jessica, Laura, Brian, Bill), offers no Bangladesh/Kolkata accent selector, and claims the TTS "can adapt to various regional Bengali accents" — [Bengali TTS page](https://elevenlabs.io/text-to-speech/bengali)
- (Non-official, vendor-run) Bengali MOS: ElevenLabs 4.0 vs Bulbul 4.3, Google 3.8, AI4Bharat 3.7. Rated by 12 native speakers per language. The page calls ElevenLabs "genuinely competitive — one of their stronger Indic languages" and says Kolkata rhythm is captured well, Bangladesh Bengali less so. The model is unspecified ("ElevenLabs Multilingual"). Published 10 Jul 2026 by Caller Digital, which routes to Bulbul (conflict of interest) — [Caller Digital benchmark](https://caller.digital/blog/indic-tts-benchmark-bulbul-elevenlabs-sarvam-google-ai4bharat-2026)
- (Non-official, anecdotal) v3 voices "go off script, hallucinate words at random, repeat phrases", while v2 was stable — [Articulate community thread](https://community.articulate.com/discussions/discuss/ai-text-to-speech-v3-hallucinations/1256191). ElevenLabs skipping whole sentences, which resolved itself — [Retell AI community](https://community.retellai.com/t/elevenlabs-skipping-entire-sentences/3590)
- Official guidance: break long text into smaller segments to reduce degradation in long generations, and regenerate glitchy sections — [Troubleshooting docs](https://elevenlabs.io/docs/troubleshooting/overview)

### Inferences
- The 30% re-take allowance looks prudent for v3. Chunking each 5,500-char episode into about 2 requests is mandatory on v3 (5,000-char limit) anyway.

### Gaps
- No native-speaker evaluation of v3 or v4 specifically in Bengali was found. No data on numerals or conjunct (juktakkhor) handling was found. A Bengali voice count would need a manual Voice Library filter in the app.

## 5. Monthly cost for 165k–214.5k chars (USD, pre-tax)

### Takeaway
Via the **API** at the published $0.08/1K (v3/v4), the workload costs **$13.20–$17.16 of usage**. The cheapest commercial-licence route is **Starter + PAYG ≈ $17.16/mo** at the high end, or **Creator at $22 flat**, since Creator's 275k API chars cover the whole volume. Via the **website UI** at 1 credit/char, Creator's 121k credits fall short, giving **≈ $30–$39/mo** (Creator + PAYG, estimated rate). **Pro ($99) is overkill.**

### Cited Findings (inputs)
- $0.08/1K for v3/v4; $0.04/1K for v4 Turbo; Creator 275k and Starter 75k included API v3 chars — [API Pricing](https://elevenlabs.io/pricing/api)
- UI: 1 credit/char; Creator 121k credits for $22; Pro 600k for $99; Creator extra minute ~$0.18 — [ElevenLabs Pricing](https://elevenlabs.io/pricing)

### Inferences (calculations)
- **A. API, v3 or v4 ($0.08/1K):**
  - Raw usage = chars / 1,000 x $0.08. That is 165,000 → **$13.20**; 214,500 → **$17.16**.
  - Starter ($6, 75k chars included) + PAYG: $6 + (214,500 − 75,000)/1,000 x $0.08 = $6 + $11.16 = **$17.16** (low end $6 + $7.20 = $13.20). This includes a commercial licence.
  - Creator ($22, 275k chars included): 214,500 < 275,000, so **$22.00 flat** with about 60k chars of headroom that can roll over. Annual Creator = **$18.33/mo**. First month = $11.
  - Pure PAYG on Free (no subscription): $13.20–$17.16, but Free lacks a commercial licence. **Not suitable for a monetised channel.**
- **B. API, v4 Turbo ($0.04/1K, supports Bengali):** 214,500/1,000 x $0.04 = $8.58. Starter's 150k Turbo chars cover most of it: $6 + 64.5 x $0.04 = $6 + $2.58 = **$8.58**. The quality tradeoff is unverified for Bengali narration.
- **C. Website UI (1 credit/char), Creator:** shortfall = 165,000 − 121,000 = 44,000 to 214,500 − 121,000 = 93,500 credits.
  - At an estimated ~$0.18/1K (extra-minute proxy): $22 + 44 x 0.18 = **$29.92** to $22 + 93.5 x 0.18 = **$38.83**.
  - If PAYG instead converts at the $0.08/1K API rate: $25.52–$29.48.
- **D. Pro, UI:** $99 for 600k credits covers the volume 2.8x over, so **$99/mo**. Not cost-effective.
- **Recommendation logic:** generate via the API on Creator ($22, or $18.33/mo annual) for safe headroom including re-takes. Use Starter + PAYG (~$13–$17) if the budget is tight. Avoid generating in the UI.

### Gaps
- The exact PAYG $→credit conversion for UI usage on Creator is unpublished, so scenario C is an estimate.
- The conflict between 121k credits and 275k API chars should be verified on the live account with a test generation.

## 6. Taxes for Indian customers (GST)

### Takeaway
ElevenLabs states that prices exclude all taxes and that taxes are added at checkout. India-based customers can pay in INR and via UPI. No ElevenLabs page explicitly states the GST rate or whether a GSTIN suppresses it, so assume 18% GST may be added.

### Cited Findings
- "Prices exclude all taxes, levies and duties." The FAQ says taxes are added at checkout — [ElevenLabs Pricing](https://elevenlabs.io/pricing); [API Pricing](https://elevenlabs.io/pricing/api)
- Customers in India can pay in INR, which appears automatically at checkout, and can use UPI. "There's no difference in pricing structure or available plans" — [Help center: pay in INR](https://elevenlabs.io/docs/help-center/account/payment-billing/can-i-pay-for-my-eleven-labs-subscription-in-inr.md)
- A Tax ID can be added or edited in billing information and applies to future invoices — [Billing docs](https://elevenlabs.io/docs/overview/administration/billing)
- Analogy only (another vendor): DigitalOcean charges 18% GST to customers with an Indian tax location. With a valid GSTIN it does not charge GST, and the customer self-accounts under reverse charge — [DigitalOcean India tax](https://docs.digitalocean.com/platform/billing/taxes/ind/)

### Inferences
- With 18% GST applied, the totals become: Creator $22 → about $25.96; Starter + PAYG $17.16 → about $20.25; UI scenario $29.92–$38.83 → about $35.31–$45.82. Inference only: ElevenLabs' GST treatment is not confirmed.

### Gaps
- No official ElevenLabs statement on GST rate, GST registration in India, or reverse-charge treatment for GSTIN holders was found. Confirm on a checkout page or invoice.
- No published INR price list was found. The INR amount is presumably converted at checkout.
