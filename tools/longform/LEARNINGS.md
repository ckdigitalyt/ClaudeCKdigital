# Learnings (appended by reviews)

- 2026-12-18: baseline 1 subscriber, 8 views. Ghost stories (মেছো ভূত, স্কন্দকাটা) chosen as lead series; thumbnails show the ghost itself with a spoken line.
- 2026-12-18: queue reordered to lead with ghost stories (2:1) — prior from market demand (Bengali horror audio is the largest story niche); verify with data by 2027-01-08.
- 2026-12-18: competitor research (Moner Bhoot, ROOTS বাংলা, হারানো পথ, কথার শিকড়; see PLAYBOOK). Changes from it,
  applied to new videos only: brighter thumbnail grade (ours mean luma 53 vs 71-129), art shows the countable
  impossibility, season-matched everyday-family settings for ghost titles, "how they lived without X" curiosity
  for sekal titles, scene sound beds + story sound effects, nightly competitor watch (reports/competitors.md).

## 2026-12-18 — ElevenLabs cast (test, not yet in production)
- Cast in tools/longform/cast.json: NARRATOR Subhajit (library), MOTHER Madhusmita, TEEN_GIRL Swati S, YOUNG_WOMAN
  Girija, YOUNG_MAN Dipankar, BOY Indrani K (animated female voice: ElevenLabs blocks designing child voices),
  GRANDMOTHER / GRANDFATHER / FATHER / GHOST designed (Voice Design, Kolkata accent). Owner: West Bengal voices only.
- kanabhulo voiced in full with the cast: 9:00, 5.4k credits, ASR CER mean 7.7% (Maya 8.9%), no skipped words.
- Speaker turns are voiced in one call each (smoother than sentence by sentence). Engine "eleven" in bvg/tts.py;
  enable by putting it first in config.yaml tts.engines once the owner approves the sound.
- The API key has no user_read permission: credit use can't be read over the API; ~5.4k credits per episode.

## 2026-12-18 — Titles: era first, Bengali only
- Moner Bhoot's top 12 (0.5-2.2M views each) open with the era and an everyday moment ("৯০-এর দশকে শীতের ছুটিতে
  মামার বাড়ি… এক লেপে পাঁচজন, পা ছ'জোড়া 😨"); কথার শিকড় / হারানো পথ open with the year ("১৯৩৬ সালে…", "২০০ বছর আগে…").
- Retitled the 3 public long videos to that shape; removed the English localisation on mechho_bhoot (English-UI
  viewers were shown the English title); fixed স্কন্দকাটা -> স্কন্ধকাটা. Queued episodes retitled the same way.
- Series label is now the ghost's name ("কানাভুলো | Bhuter Golpo") or "সেকালের গল্প", leaving room for the hook.

## 2026-12-18 — Owner feedback: variety, older grandmother, better music and sounds
- Titles: no single formula. Shapes rotate (era, time+place, count, quoted line, question, person, then-and-now);
  write_episode.variety() rejects a title whose first two words repeat any of the last 6, or a 3rd era opener in a row.
- Openings: every script had "এ গল্প … চলুন, ফিরে যাই সেই রাতে" + "উনিশশো X, পৌষ মাস।". Rewritten for the queue;
  the validator now rejects both (the place/year lower-third already shows the date).
- Grandmother re-designed as ~80 years old (median pitch 157 Hz, breathy, slow); voice e24fEDlI4yhWYjObbZiw.
- Music + sounds: ElevenLabs library in assets/eleven (15 music cues, 2-3 per mood; 6 looping beds; 11 effects),
  ~18k credits once. Each episode rotates variants by publishing position, so consecutive videos never share a
  cue; the outro theme stays the same (channel signature). Grow the library by 2-4 cues a week when credits allow.
  Recorded music is levelled ~13 dB under the voice. Procedural sounds remain the fallback.
- Production voice switched to ElevenLabs (owner approved the sound); Maya is the automatic fallback.

## 2026-12-18 — Fifth reference channel: সেকালনামা (UCLOrx04shewVMIf9eupskxw)
- 15 Nov 2026 start, 3.5M views, 17.8k subs, ~1.5 videos a day. Kalighat-pat art. "জমিদারের একদিন" (1.2M) was
  followed by 24 zamindar videos: double down on a winner. Lists sources and flags hearsay in descriptions.
- Applied: follow-up rule in PLAYBOOK (lesson 8), "a day in the life" sekal format, "দ্রষ্টব্য:" line in sekal
  descriptions (queued sekal episodes updated), plain no-emoji sekal titles as an alternate shape.
- বোবায় ধরা's title no longer opens with "৯০-এর দশকে" (Moner Bhoot's signature).

## 2026-12-19 — Child voices and narrator tuning
- Narrator: v4 renders Subhajit brighter than his library sample (159 vs 137 Hz). stability 0.7 / similarity 0.9
  / speaker boost / speed 0.95 is closest (ECAPA 0.81); pitch-shifting him down made it worse. Owner: "good now".
- No Bengali child voices exist and designing them is blocked. Auditioned 10 options; the owner chose
  মিনু = Snigdha - Warm, Soft (library, TEEN_GIRL) and বুলু = Indrani K unshifted (BOY). Use these roles for every
  similar character in future episodes. (cast.json "fx" pitch shift exists but is unused.)
- Lines can carry "tone" (scared, crying, whispers, ...): sent as ElevenLabs audio tags, acted not read aloud.

## 2026-12-19 · Image style switched to C (owner's choice)
- Style test (4 styles x 2 scenes + thumbnail mocks, compared with the 5 reference channels): C, a stylised 2D
  animated film still, read best at phone size (bright moonlight, clearly visible ghost) and looks like none of the
  reference channels (Moner Bhoot flat cartoon, সেকালনামা Kalighat pat, হারানো পথ ink comic, ROOTS retro poster,
  কথার শিকড় painterly). A (calendar-art gouache) was too dim; D (folk) came out as B plus a border.
- The owner approved C. All unbuilt episodes and the writer's example now carry the C style string, with
  "realistic body proportions, every character looks their stated age" added (raw C made a 15-year-old look 11).
  THUMB_STYLE is now animated close-up, not oil painting. কানাভুলো (built 19 Dec) is the last calendar-art episode.
- shankhachunni had been pre-painted in the old style; its img_dir moved to shankhachunni_c so the old cache is not
  restored (cache deletion is not possible from here).

## 2026-12-19 · Owner review of কানাভুলো: pictures and sound
Found: heads cut at the top; Bulu (10) painted as a grown man in one shot and ages drifting elsewhere; three
identical old men; a widow in red bangles and a wristwatch on a 1965 village man (period/place); crickets too faint.
Root causes and fixes (all future pictures):
- The prompt named each referenced person only by name ("Image 1 shows Bulu."), so the age lived only in the
  reference picture. Now the full identity (age, face, hair) goes in, plus "must look exactly the age given".
- Episodes carry "setting" (place, district, state, year) in every prompt, and a CULTURE line (widow: white
  borderless sari, no bangles/sindoor; married: sindoor, shankha-pola; dhoti/fatua/chador; nothing newer than
  the year). The writer must give the setting and the age as a number; the validator checks both.
- Headroom line in every prompt with people; the video crop keeps more of the top (cover fy 0.45 -> 0.3).
- Unnamed groups: the writer must describe each person differently, left to right.
- Prefer 1-2 named people per new picture: with 3 references FLUX klein mixes faces and ages.
- Sound: bed default 0.09 -> 0.2 (about as loud as the music) and music at 0.8 under a bed; a tense night or
  storm stretch needs a spot sound (owl, jackal, dog, steps, thunder) at least once a minute (validator).
- Review before release: images_cf writes _sheet.jpg; the daily run pushes it to voice-test-results/sheets/,
  and editing a shot's prompt repaints it on the next run (the prompt is kept beside each picture).
- Today's কানাভুলো was patched without new pictures (all free image quotas spent): s10 -> the veranda
  picture of Dida, Minu and child Bulu; s62 -> the lantern-carrier by the bil; a louder cricket bed plus owl,
  dog and jackal mixed onto the finished audio; re-uploaded in place of the first upload.

## 2026-12-19 · Night ambience that breathes (owner: a steady cricket level is monotonous)
- Each scene sets the bed level by mood (hush 1.15, mystery 1.0, reveal 0.4: insects fall silent when danger
  is near) with +-20% random variation; levels are joined by 2.5 s ramps, then a slow two-sine swell (+-30%,
  11-29 s periods) and a 3-5 s lull about once a minute. On কানাভুলো the bed now ranges ~14 dB over a stretch.
- build_episode adds distant owls, jackals and dog howls by itself in the pauses of night stretches: one every
  30-55 s, panned left/right, never within 20 s of a scripted sound, never the same kind twice in a row.
- The end card now fits the series (ghost episodes no longer say "ফিরব সেকালে").

## 2026-12-19 · Cloudflare spending rule (owner)
- (Raised to $10/month by the owner on 25 Dec 2026.) Owner later set the limit at $7/month in all ($5 plan + max $2 usage), enforced by images_cf.py (period from the 19th,
  ≤160k extra neurons a period, ≤12k a day). Earlier note, superseded: the owner allowed NO usage charges beyond
  $5: Cloudflare images stay inside the free 10,000 neurons per UTC day (guard in images_cf.py, counter
  voice-test-results/cf_usage.json, stop at 9,000). Anything that would cost more needs the owner's OK first.
- Budget per day ≈ 47 shots; spend it on the next episode first, fixes second. কানাভুলো was not remade.

## 2026-12-19 · First picture review (শাঁকচুন্নি, style C)
- Good: Putul, the bride and Thakuma keep their faces and ages across shots; style C reads well.
- Fixed by prompt: s02 (the model put the girl IN the pond: say "standing dry on the steps" and describe the
  reflection), s07 (brutish men blowing conches: conch is blown by women; describe each bearer), s08 (mountains
  behind Nadia), s31 ("terror" came out as anger: spell out wide eyes, open mouth, tears), s52 (a black void and
  Western houses: describe what is inside the hollow and the thatched huts behind).
- Rules added for every picture: Bengal plains are flat (no hills unless the setting says so); houses mud,
  thatch, tin or old brick, never Western. A rule shared by all shots no longer repaints every shot (only a
  shot whose own text changed is repainted).
- Murky night pictures are lifted at render time (mean luma < 0.24 -> ~0.30): faces read, still night.

## 2026-12-19 · Music rotation
- Each cue of a mood now takes the next track of that mood (`music_cue` counts cues per mood), so one episode no longer repeats the same loop scene after scene.
- Added longer tracks for the moods used most: mystery_4, mystery_5, hush_4 (~110 s) and reveal_3 (~83 s). Lead and tail silence trimmed so loops have no gaps. Mystery now has 5 tracks, hush 4, reveal 3.
- Cost about 6.75k ElevenLabs credits (estimate); credits are shared with the voices, so make new tracks only for the main moods.

## 2026-12-19 · Signature ending
- Every long video now ends with the same closing theme (`assets/eleven/music/signature.mp3`, 14 s, esraj + tanpura + santoor):
  it starts ~0.5 s after the last line, plays whole from its first note, is not ducked, sits ~3 dB under the voice and
  rings out under the end card. The tail grows to fit it (~15 s), also time for YouTube end-screen elements (5-20 s).
- The story music gives way to it 1.5 s after the last line. Shorts keep their 3 s end (they loop; no sting).
- To change the signature, replace the one file; never rotate it (recognition comes from repetition).
- Incident: the old Maya test workflow ran on a push to tools/voice_test/ and force-pushed voice-test-results,
  wiping the Cloudflare spend counter. Both force-pushing workflows now write only their own folder; Maya is
  dispatch-only; the counter keeps per-day floors (SEED). Never force-push that branch.

## 2026-12-19 — সেকালনামা zamindar series, re-checked (52 videos, 3.61M views, 18.1k subs)
- Hit, then decay: জমিদারের একদিন 1.25M (23 Nov). Zamindar/babu follow-ups: median 87k in the hit's week, about
  6k in each week after (12-17 days old, so not just age). Their duration jump to 24-27 min (15 Dec) did not lift it.
- Winners have a person, a conflict or a contrast: fall from grace (জমিদারি চলে গেল, রাজার ছেলে কেরানি 174k),
  scandal and excess with a number (এক বরের ৮০ বউ 136k, লাখ টাকার বিয়ে 181k, কাচারি 229k, রক্ষিতা 110k),
  food and the household (জামাইকে একান্ন পদ 185k, অতিথিশালায় দুশো পাত 68k, হেঁশেল 66k), and the panoramic
  "one whole day" (1.25M). Losers describe a custom or object with nobody at stake (রথ 3.9k, দোল 1.7k,
  নবান্ন 2.6k, হাতিশাল 2.3k, পোষা বাঘ 1.5k, পাঠশালা 2.0k).
- Titles that won pair luxury with its cost or a fall ("...আর ঘরজামাইয়ের কপালে জুটত খোঁটা",
  "...আর রাজার ছেলে হলেন অফিসের কেরানি").
- For us: keep story-first episodes (a person and stakes); food and household topics travel well (paan);
  a zamindar-house story about the end of zamindari (West Bengal Estates Acquisition Act, 1953) is a strong
  candidate; follow a hit with 1-2 sequels, not a series.
- Packaging check (19 Dec) against পুরনো পাতা (story-format sekal, median 28k: "[emotional twist] 😢 সেকালের X-এর
  একদিন"), the food-history hits (500-730k: "হাজার বছর আগে বাঙালি কী খেত?", "১০০ বছর আগে বিয়েতে কী খেত বাঙালি?")
  and paan-history videos (max 3.4k: titles and thumbnails that only say "পান" / "পানের ইতিহাস"). Rules: name the
  food in the first words, ask a question about "বাঙালি"; thumbnail = one big emotional face or an abundant
  close-up of the food, 2-3 huge words in yellow and white. A topic label alone does not sell.

## 2026-12-19 — What West Bengal history pulls now (views a day, ~1,500 videos since Dec 2025)
- Fastest: everyday-life nostalgia. সেকালের বিয়ের ভোজ, হারিয়ে যাওয়া খাবার 1.07M in 7 days (152k a day);
  সেকালের মধ্যবিত্ত সংসার (মাসপয়লার ইলিশ, রেশনের লাইন, বাবার মাইনের দিন) 82k on day 1; ১৯২০-র শীতে লেপ
  ছাড়া ঘুম 702k (41k a day); চড়ুইভাতি 350k. Earlier lost-wedding-food videos 1.42M, 730k, 525k.
- Next: Kolkata origin stories (টালা ট্যাঙ্ক 486k, Howrah station 920k, Salt Lake 342k), pirates (মগের মুল্লুক
  1.98M), Plassey aftermath (মীর জাফরের শেষ পরিণতি 682k), Raghu Dakat (animated story 6.7M in 2025).
- All-time WB history millions: Howrah Bridge (4-7M x6), Kolkata 200/300 years ago (9.9M, 5.8M), Plassey/Murshidabad
  (1.8-5.6M). Bhawal Sannyasi tops out at 468k (mostly Bangladeshi viewers).

## 20 Dec 2026: collage pictures from a multi-era "setting"
paan_itihas came back with inset panels and framed mini-pictures of other eras in 11 of 41 shots. Cause: the
episode "setting" listed every flashback era, and images_cf.py sends "setting" with every picture. Fix: episodes
that move between eras or places carry a one-place "paint_setting" (used for pictures instead of "setting"), and
every prompt now ends with a no-collage rule. Only the bad shots were repainted.

## 20 Dec 2026: a partial picture cache shadowed the reviewed one
The daily run's "paint ahead" for biyer_bhoj ran alongside paint-episode, found no cache yet, painted 5 shots before the
daily Cloudflare cap stopped it, and saved that partial folder as the newest `lf-img-biyer_bhoj-*` cache. restore-keys take
the newest match, so the next build would have repainted ~45 reviewed pictures. Fix: both workflows run
`fill_from_sheets.sh` after restoring, copying any missing picture (and its prompt .txt) from voice-test-results
`sheets/<episode>/`; paint-episode now publishes the .txt prompts too. Don't start paint-episode for the episode that
today's daily run will paint ahead. Also: the image model ignores "without a blouse"; "sari wrapped over both shoulders
like a shawl, arms bare from the shoulder, no stitched blouse, no sleeves" is the stronger wording, and a food-only shot
needs "no people, no hands" or people get added.

## 20 Dec 2026: documentary format (owner: replicate the reference documentary)
- Reference: "সেকালের বিয়ের ভোজ: বাঙালির পাত থেকে হারিয়ে গেল যেসব খাবার | Lost Foods of Bengali Weddings" (Banglar Purba Katha,
  channel 2 weeks old, 1,600 subs): 1.09M views in 8 days, 9:43, 213 comments. Its other 3 videos got 375-12.6k, so it is an
  outlier: topic + wedding season + nostalgia did most of the work. What it does: one narrator; realistic oil-painting
  pictures; a cold open at the bhiyen at dawn with a trick paid off late; era chapters; Kolkata vs old Dhaka; a sources list
  in the description; bilingual title "বাংলা: … | English"; thumbnail = big gold 3-line text + a banana-leaf feast.
- biyer_bhoj rewritten as a documentary (no characters' voices, "format": "documentary", realistic oil style). The old
  story-style picture string asked for "dramatic moonlight", which is why moons appeared in day scenes.
- YouTube blocks yt-dlp from this container and from GitHub runners (bot check); ref-video.yml still gets the Data API
  metadata and the uploads list. Thumbnails load from i.ytimg.com.
- Paan s43/s51 (20 Dec): with three reference faces the image model swapped ages twice (Tublu drawn as an old man, then
  as a girl). A group picture keeps ONE named person as a reference; others are described without references or blurred.

## 21 Dec 2026: ghost-story packaging research (research.yml, 262 long videos from the last 60 days, 8 searches)
- "The new bride is not human" is proven (মনের ভূত শাঁখার শব্দ 780k, এক ঘোমটার নিচে নিঃশ্বাস দু'জনের 389k, Golper Bookshelf নতুন বউ 2.8M).
- Strongest hook is still one countable impossibility (MONER BHOY "আমাকে ডাকল ১৩ বার" 1.3M in 8 days, House of Mystery "পঞ্চম থালা" 662k).
- "Bhuter Cartoon" is on nearly every Bengali horror hit; "শাঁকচুন্নি" alone pulls kids' comedy cartoons, so lead with the story
  moment and keep the ghost's name as a tag. Thumbnails: the ghost big (or half-human, half-ghost), 2-4 words.
- Shankhachunni went out as "বিয়ের চার দিন পর পুকুরঘাটে দু'জন… জলে ছায়া পড়ল একজনের 😨 | শাঁকচুন্নি | Bhuter Cartoon" with
  thumbnail "জলে / ছায়া নেই!" over the bride's grey face (owner's pick).

## 2026-12-22 — picture review of biyer_bhoj (wedding-feast documentary), 4 passes, 21 shots fixed
- "no window" is not enough: the model keeps adding a window with a hill view. Say "at night inside a closed room with solid walls all round, no opening, nothing outside visible".
- Naming a period ("twelfth-century") does not stop shirts, glass lanterns or tin roofs: state the clothes ("bare-chested, only a white dhoti, no shirt") and the lamp ("open earthen saucer oil lamp, no glass").
- The word "pigeon" paints live birds even with "roasted"; describe cooked meat without naming the bird.
- "no red chillies" still painted dried chillies on a spice stone; "absolutely no chillies of any kind, nothing red" worked.
- Luchis came out as balls or pastries until described as "Bengali puris: thin flat circular puffed breads"; chandrapuli needed "half-moon pressed sweet with a straight and a curved edge".
- Supari painted as garlic cloves until "hard brown nut pieces, not garlic, nothing white".
- Hands in close-ups got red blotches; "smooth even skin with no marks or spots" fixed it.

## 2026-12-22 — packaging research for food-history documentaries (YouTube Data API, last 365 days)
Top Bengali food/wedding-history long videos: "বাঙালির পাত থেকে হারিয়ে গেল যেসব খাবার | The Lost Foods of Bengali Weddings"
(1.43M), "সেকালের বিয়ের ভোজ: … হারিয়ে গেল যেসব খাবার" (1.22M, 122k/day), "বাঙালির খাবারের ইতিহাস | প্রাচীন বাংলার খাবার" (685k),
"১০০০ বছর আগে বাঙালিরা কী খেত? আলু-লঙ্কা আসার আগের…" (554k), "আজকের বিরিয়ানি নয়! ১০০ বছর আগে বাঙালি বিয়েতে কী খাওয়ানো হতো?" (526k),
"দাদু-ঠাকুমার আমলে বিয়ে ঠিক এভাবেই হতো!" (392k), "১৮২৬ সালের হোটেল: না ছিল প্লেট…" (297k).
- Titles: a number of years ("৮০০ বছর আগে", "১০০ বছর আগে") in nearly every hit; then either a question ("কী খেত বাঙালি?"),
  a loss ("হারিয়ে গেল"), or a contrast/negation ("আজকের বিরিয়ানি নয়!", "না ছিল প্লেট"); an English tail after "|".
- Thumbnails: huge 2-3 line Bengali headline filling 40-50% of the frame (yellow/white, heavy outline), a warm saturated
  feast (banana-leaf plate close-up, or long rows of guests eating), often a red bottom banner with one fact, no series badge.
  "৮০০ বছর আগের বিয়ের ভোজ/পাত" is already taken by two 1M+ videos: don't copy their exact words.
- The thumbnail and title must add to each other, not repeat: thumbnail asks, title answers with a surprise (or the reverse).
- thumbnail.py now takes "strip" (a bottom-left red banner) for this style.
- Faces (22 Dec): of the 9 top food-history thumbnails, the two biggest (1.43M, 1.22M) show no single big face (rows of
  small diners, or food only); a big expressive face appears in 2 (685k, 160k). Broad studies: faces ~neutral overall and
  niche-dependent (SEJ, 300k videos); education uses faces less (57%) than vlogs (~90%). So food/crowd stays the default
  here; a warm, story-true face (Thakuma) is the test variant C, swapped in only if A's CTR is weak.

## 2026-12-22 — owner's 15 picture notes on the wedding feast (what fixed them)
- When narration names foods, the picture must show exactly those foods, nothing else. Split a long list over two
  shots (s51/s51b, s52/s52b) rather than crowd one leaf; say "exactly these items and nothing else", "separate heaps
  with leaf showing between them", and "no people, no hands" (otherwise hands and guests creep in).
- A curry the owner wants as "dal" must be dal only: no fish head in the bowl, even if the narration mentions one.
- Luchi: every "puffed ball/balloon/puri" wording gave buns or dumplings. What worked: "thin round fried flatbreads,
  each the size of a saucer and only as thick as a pancake, smooth pale cream-gold surface with soft wrinkles where
  the puff has settled, lying flat" + "not buns, not balls, not loaves".
- Rasgulla: "perfectly smooth round white spongy balls, each a plain sphere with no pleats, no folds, not dumplings,
  not momos" (plain "rasgulla" gave pleated momos). Pantua: "gulab jamuns, smooth round soft deep-brown sweets".
- Paan: "betel nut" painted walnuts; "a green betel leaf folded into a neat triangle" works.
- Fish kalia: "whole fish" keeps appearing; "thick square boneless chunks of fish each with a strip of silver skin".
- Papad: "a very thin brittle crisp disc covered all over with tiny raised bubbles, not a roti, not a tortilla".
- Bucket: "carrying by its curved wire handle one round brass bucket ... the only bucket in the picture".
- Hands: "exactly two arms and two hands" fixed the 3-handed sweet-maker; for hand close-ups ask for "exactly one hand
  and one forearm in the whole picture" (asking for two hands gave three).
- Hills again appeared in Kolkata and village scenes; "inside a closed courtyard surrounded on all sides by tall old
  houses, nothing beyond visible" / "a narrow lane between mud walls, no distant view" removed them.
- Never hold one picture for more than ~10 s: a scene with one shot reused (s01/s02, s16/s17) reads as a freeze.

## 2026-12-22 — Why views stay low: the first minute (retention curves added to the report)
- Retention, Suggested traffic (75 of the channel's first 219 views): qKFgwR-_O2c kept 65% at 0:26, 45% at 0:51,
  30% at the end; F6qhfBvROzM kept 64% at 0:26, 36% at 0:51, 13% at the end. Subscribers watched 50-100%.
- The drop is during the calm setup right after the cold open (title card, "X বছর আগে…", the household) with one
  picture held 9-12 s. Rules now: writer keeps tension in every scene before 1:00 and puts the first eerie event of
  the main story before 0:50, with 2-3 on-screen word callouts; the build cuts the first 75 s to <= 4.5 s per picture.
- The fastest-growing channel in the niche (মনের ভূত) uses a recurring child cast in a consistent look, an on-screen
  callout of the impossible detail, and one dark room. Take the principles (recurring family, callouts), not the look.
- YouTube's 2026 "inauthentic content" guidance names narrated stories and slideshows with only superficial
  differences as demonetisable: each episode needs a genuinely different story and hook, never a template refill.
- Strategy: ghost stories only until one passes 1,000 views; sekal episodes wait in the queue.

## 2026-12-23 — Owner review of boba_dhora (private build)
- Hero changed to a boy (বাপ্পা); a ghost never sits on or touches a child, it sits nearby and comes closer
  (rule added to write_episode SYSTEM). Thumbnails and titles follow ("বালিশের পাশে", not "বুকের ওপর").
- Whoever speaks a line must be in that scene's picture (Ma's line was shown over Baba): scene 10 now has a Ma shot.
- A quoted line inside a quote confused the owner ("বউমা" with no bride on screen): keep nested quotes plain.
- Two pictures came out photographic / pencil-sketch: the style string sat at the end of a ~2,300-character prompt.
  images_cf.shot_prompt now puts the art style first as well.
- Grandmothers are about 65 and use ELDER_WOMAN (the ~80 GRANDMOTHER voice sounded too old).
- End card says "পরের ভিডিওতে আবার নতুন গল্প" (not ভূতের: the channel has other stories too).
- No animated talking mouths (owner: does not look good). Blinks, breathing, flicker and dust are fine.

## 2026-12-23 — Owner review of the animated boba_dhora (9B4Sg6vykeg)
- 2:04–2:14 (s19 rooftop at dusk, s04 empty lane): the lamp-flicker effect fired on bright patches of sunset sky and
  wall, so one spot pulsed in the open air. Flicker now runs only when the shot's prompt names a lamp, lantern, candle,
  fire or bulb (whole-word match: "woven" is not an "oven"), and it is slower and softer. Outdoor day and dusk skies get
  a few distant birds crossing slowly instead (white egrets under dark cloud, crows in light), drawn behind people.
  Rule from the research: move only what would move in life, slowly, and never draw the eye from the story.
- Hands: 5:09 (s40) Thamma had three hands, 5:20 (s41) a hand on her shoulder from nowhere, 6:06 (s49) a malformed
  hand close-up, 7:51 (s59) a misshapen head and three hands. All four slipped through my review: the review sampled
  one frame every 6 s at thumbnail size. From now on every painted picture is looked at once at full size and its
  people's arms and hands are counted before a build. Prompts with people now carry an anatomy line (two arms, each
  joined to its own shoulder, five fingers, normal round head). Avoid touching between characters unless the
  narration needs it; when it does, compose from the side so each arm can be traced to its shoulder, and hide the
  other hand (in a lap, holding the sari end).

## 2026-12-23 — First full review (8 long videos, 18 public Shorts, 7 days; 292 views, 5 subscribers)
Small numbers: one viewer moves a percentage, so these are signals, not proof (confidence noted).
- **Food history beat every ghost story** (moderate): biyer_bhoj ("রসগোল্লা তখনও জন্মায়নি!…", 22 Dec) went from 7 to
  214 views in its first ~29 h; the ghost episode released the same evening (shankhachunni) has 6. Before it, the best
  long video had 73 views in 5 days. The niche agrees: ROOTS বাংলা's food-history videos are its biggest (704k; "মাছ
  ছাড়া বাঙালির চলে না…কেন?" 9k/day this week). Traffic source still to confirm when analytics catch up (24-25 Dec);
  if it is Suggested next to those videos, food history is a repeatable lane.
- **Ghost stories so far 6-73 views** each, while Moner Bhoot gets 35k-160k a day with the same genre: the demand is
  there; our packaging and first minute are not yet. CTR where measured: 2.1% (skondhokata, 1,163 impressions),
  4.1% (mechho_bhoot, 1,254), 4.3% (kanabhulo, 138). Healthy is 5-10%. Those used the old dark painted thumbnails.
- **The first minute loses half the viewers** (high): retention at 10% of the video 38-46%, then nearly flat to the
  end (skondhokata 29% still there at 90%). Those who get past the opening stay; the hook and the first scenes are
  the problem, not the story's middle. Rules from 22 Dec (eerie event before 0:50, fast cuts) apply from boba_dhora on.
- **Traffic is almost all Suggested** (RELATED_VIDEO): YouTube places us next to other Bengali story videos. No Browse,
  no Search yet. So titles/thumbnails must win against the video beside them (Moner Bhoot, ROOTS) in that panel.
- **Shorts are not working** (high): 18 public Shorts, about 200 views in total, 12-68 impressions each, 0 subscribers.
  The Shorts feed barely tested them. Three Shorts per episode costs quota and build time for almost nothing.
- **Rework cost**: most episodes were rebuilt 1-3 times for picture errors the owner found (hands, realistic
  frames, wrong person on screen). The full-size picture review before every build (23 Dec) is the fix.
- Superseded: "ghost stories only until one passes 1,000 views" (22 Dec). The first video near that pace is food history.

## 2026-12-23 — What already works for our audience (viral.py; full report is the "viral" workflow artifact)
- Owner: don't reinvent the wheel; take topics that are already viral for this audience and vary them. Rule: the
  theme yes, never another channel's plot, script, title wording or characters (copyright, reused-content policy).
- Ghost: the biggest Bengali ghost videos by far (10-127M views) are bright, funny-scary family CARTOONS (a fish-
  eating ghost and the barber 127M; witch/ghost cartoons 10-32M in months). Adult nostalgic ghost stories top out
  near 2.6M (Moner Bhoot: winter at the mama-bari, a three-part nishir daak series, a bride-viewing visit, a new
  bride's conch bangles). Multi-part series binge well.
- History/food: zamindar life (a zamindar's day 1.26M; the zamindar kitchen; a zamindar's wedding), pirates of
  Bengal 2M, the Bargis, Thugs, Raghu Dakat, lost wedding foods 1.4M, food before potato and chilli 0.55M,
  history of Bengali food 0.7M. Shortlist added at the top of topics.txt.

## 2026-12-23 — Scripts written from the proven topics (weekly writer)
- Six episodes queued ahead of the rest: zamindar_heshel (food), patri_dekha (ghost), alu_lonka_age (food),
  mamar_bari_sheet (ghost), ekanore_1 / ekanore_2 (two-part ghost, the one-legged palm spirit একানড়ে at noon).
- The ghost stories use the recurring family (tools/longform/CAST.md: Minu 15, Bulu 10, Dida about 65).
- Picture-review watch points: the seven shadows count (patri_dekha s13), the ghost widow vs Dida (both in white),
  একানড়ে painted with two legs, noon pictures with a moon (the shared style string says "dramatic moonlight"),
  the few shots where one hand rests on another person.
- The two-part story is the binge test (PLAYBOOK lesson 6): compare part 2 views with part 1 after 7 days.

## 2026-12-24 — Weekly pipeline review #1 (16-24 Dec; scheduled task, Sonnet)
- **Repaints**: pithe_bhoot 4 rounds (#172, #174, #175, #196; 10 + 3-hand + extra-boys + a 4-handed girl), zamindar_heshel
  5 rounds (#182, #191, #192, #193, #194; 15 + 5 + 2 + 1 pictures). About 45 paint-episode runs since 21 Dec, all green.
  Repeating causes: taps and glass panes in 1890s kitchens, shirts on villagers, moon/hills seen through windows (the
  shared style string says "dramatic moonlight"), a person painted twice, a character drawn wrong (Pishima young,
  Nitai bearded), extra hands. **Shared fix**: `images_cf.shot_prompt` now adds PERIOD (for settings dated before 1950),
  NO_MOON (unless the shot text names the moon) and ONCE (each person once, no twins) to every people shot; test in
  tests/test_prompt_rules.py. Still open: the style string's "dramatic moonlight" lives in each episode file (script
  work, not touched here); a "one cook" shot is still safest with exactly one person in the prompt.
- **Builds**: daily build 40-115 min, almost all in "Make and upload the episode" (14-65 min and growing with the
  parallax and animation work); paint runs 40 s-5 min. Only failure in the window: 23 Dec 17:35 (dak_harkara/pithe_bhoot
  title-card `card_t` None in make_short), already fixed by #179. Two daily runs on 24 Dec 00:55/00:57 were cancelled by
  hand. No failed upload check yet (preflight is only a few hours old). **Change**: removed the Maya venv install
  (~47 s) from longform-daily.yml; the voice chain is ElevenLabs only, so it was dead weight on every run, including
  runs with nothing to build. Kept the Hugging Face cache step (the depth model uses it).
- **Cloudflare** (cf_usage.json, period from 19 Dec): 21,913 / 37,736 / 29,585 / 8,370 / 38,387 / 23,880 neurons a day.
  Overage over the free 10k/day = 101.5k neurons = about $1.12 of the $2 usage allowance; the code cap is 160k, so 58k
  remain (about two more heavy repaint days). At this pace the cap is reached about 27 Dec and painting stops until the
  period resets on 19 Jan. Repaints are the cost: one fresh episode (~40 shots) fits inside the free 10k, a repaint
  round of 15 pictures does not. 22 Dec's 8,370 may be an undercount (the counter was wiped once before).
- **ElevenLabs** (estimate, ~1 credit per character): a script is 5.0-6.0k characters (cartoon pithe_bhoot 2.6k).
  Ten videos voiced since 16 Dec = about 45k fresh characters, but every rebuild voices the changed scenes again, which
  is how the 40k ran out on 23 Dec. 14 scripts wait unpublished = about 76k credits for one voicing each; with the two
  Maya-voiced videos redone (~8k, owner's call) and normal rebuilds the 121k Creator month still holds if rebuilds stay
  under about 1 in 3. Warning sign: more than 20 rebuilds a month.
- **Queue**: 22 episodes in queue.txt, 4 approved (3 already published), so only zamindar_heshel is built-and-ready;
  13 scripts (patri_dekha ... dai_ma) have no reviewed pictures. The weekly writer is ahead of the painter/reviewer:
  the bottleneck is the picture review, not scripts. Do not write more scripts until the review catches up.
- **Needs the owner**: re-voice the two Maya-voiced public videos? (rule: published videos stay untouched unless the
  owner asks); whether to raise the Cloudflare cap if painting stops before 19 Jan.

## 2026-12-24 — Deep review of the 14 waiting scripts before voicing (reviews in tools/longform/reviews/)
- GO: harano_khabar, then alu_lonka_age. The other 12 are on HOLD; reviews/README.md has the ghost gate and the history
  gate that turn a HOLD into GO, and the order to do it in. Voice nothing on HOLD.
- **Check the hook against the original, not only the plot.** patri_dekha and mamar_bari_sheet had their own stories, but
  their titles and counts sat next to the exact videos the themes came from (no shadow at a bride-viewing; five
  children in a quilt). In Suggested they would appear beside those videos. Lead with the part only our story has.
- **Don't answer the title's question early, or on the thumbnail.** alu_lonka_age named the old "heat" at 2:04 and in the
  thumbnail strip; it now stays hidden until 6:18.
- The four oldest sekal scripts (dak_harkara, goalondo_steamer, dai_ma, prothom_maine) fail the first-minute rule: calm
  setup, no event before 0:50. Rewrite before use.
- Never let a ghost undo a knot on a child or give a wife's age in passing: both slipped through (fixed).

## 2026-12-24 — Documentary research and borofer_jahaj (reviews/research_documentary_2026-12-24.md)
- "How they managed without X" is the most repeatable winning type, but the winner always has one physical fact that sounds
  impossible (ice in Bengal, tea refused when free, an eating-house with no plates). A topic alone (heat, sweets, a safe) flops.
- **Check a script's central twist in a source from the time itself.** Many modern articles say the American ice came packed in sawdust;
  the 1833 journal says tanners' bark. The reviewer caught it before any credits were spent.
- **The pictures can leak the answer.** The first ten seconds showed the packing on the ice before the narration asked what it was.
- images_cf: mark a shot `"abroad": true` when it is outside Bengal (drops the "Bengali faces, never snow" rule), and `"period": true` when an
  old scene sits in an episode whose paint_setting has no year (adds the no-taps, no-glass-panes rule).

## 2026-12-24 — Online painting only, and real archive pictures
- **Pictures are painted online only** (owner, 24 Dec): the same model run on GitHub's CPUs followed prompts far worse
  (invented onlookers, bulbs in 1850, a third hand), took 30-60 minutes a picture, and was removed. A small extra
  Cloudflare spend inside the $7 month is fine: paint-episode.yml `extra_neurons` (max 10,000 a day, ~11 cents).
- "no people" counted as people, so close-ups of things got every rule about faces and saris. `shows_people()` fixes it.
- A documentary shot may show a real out-of-copyright picture: `archive_frame.py` frames and labels it, `"archive"` on
  the shot shows it with a camera move only. Never animate the content of a real picture. Credit it in the description.
- Painted documentary pictures get drifting cold mist where their text has mist, plus ripples on sea and ocean.
- Wikimedia refuses full-size originals to this machine: ask for its standard thumbnail widths, slowly.

## 2026-12-24 · Ice video: wrong hands and legs got past review (owner)
- The owner found a loose forearm (1:58) and wrong horse legs (3:11); a recheck found a man with three hands (6:08). The
  first review looked at small frames. Before every build count each person's hands and each animal's legs at 900 px or more.
- What paints cleanly: arms folded, hands out of the picture or behind an object, animals in full side profile at a distance.
- One picture stood in for four scenes, so its fault showed four times: use a picture with people or animals at most twice.
- `inputs[only]` on paint-episode.yml repaints every id named: to look at a picture, fetch it, never list it there.

## 2026-12-24 · Thumbnails for "how they lived without X" videos (36 real thumbnails compared by eye)
- The biggest hits (16.5M, 6.6M, 4.2M, 1.5M; four uploads, Hindi) use one recipe: a year or "100 years ago" across the top, a red label
  "there was no X", a black label "so what did they do?", and the odd object huge in a warm scene with 3-5 people round it.
  An arrow points at the object in the two largest. Repeating the title's question on the thumbnail did not hurt them.
- A side-by-side of two objects with one word each also won very big (Veritasium's iced drinks, 12.6M).
- The weak ones (under 5k) name a topic ("a zamindar's luxury", "the cost of an elephant") and ask nothing. Copying a hit's packaging does not
  work alone: the same wedding-feast thumbnail and title made 1.37M on one channel and 10k on another.
- Check the direct rival's thumbnail before drawing ours: our first ice thumbnail (a surprised man holding a glowing block) was
  the same picture idea as the Hooghly ice video (239k).
- vidIQ, 500 breakout videos, June 2026: a face in 69% (80% of the top 50), an exaggerated face in only 5%, a median of 5 words.
  It has no history figure, and shows what hits share, not what causes them.
- Painting 1833 crowds: write "bare brown chest and shoulders" for each man and boy, or the model adds collared shirts. A sari on a second
  woman came out wrong twice: use men and boys, or one woman.

## 2026-12-24 · Code-drawn films (film.py, film/NAME/film.html)
- A film's drawings are timed to the recorded voice; review stills at three moments of every shot on the real timing before mark_reviewed.
- Bells or any sound the story is about need their own layer over the finished mix: in the music bed they are ducked under the voice.
- Keep the moon out of forest shots: leaves tear it into crescent shapes.

## Mail-runner videos on YouTube (research run 51661187546, 24 Dec 2026)
Thumbnail and views: runner in full sprint, robbers watching from the trees, "ঘণ্টা শুনেই ডাকাত পালাত!" 241k in 15 days (কথার শিকড়);
postman reading a letter, "100 साल पहले चिट्ठी कैसे पहुँचती थी?" 138k (Krishna Docs); "রানারের মাইনে কত?" 41k; still runner with a tiger
behind, "डाक पहुँची... डाकिया नहीं!" 39k (61x that channel's average); "বাঘের মুখে চিঠি!" with a leaping tiger 24k; "ডাক-রানারের এক রাত!" 20k.
Lost-jobs lists do better than any runner video: 760k (Dhaka, 6 jobs) and 582k (Kolkata). Drawn thumbnails should match a drawn film (owner).

## 25 Dec 2026: "no X" in a picture prompt paints X (purono_rannaghar)
- FLUX has no negative prompt. The shared rules ("no glass panes, no snow, no moon, no shirts, except tulsi beads") put just
  those things into about 30 of the first 43 kitchen pictures: panes, snow, hills, bulbs, beads, third arms.
- `"prompt_mode": "lean"` in an episode sends only style + who + scene + place, about 700 characters, everything stated
  positively. Most pictures passed after one repaint. Use it for every new painted episode.
- Also learnt: "firelight"/"oil lamp" in the style paints fire in every pot; "YouTube thumbnail" paints fake lettering;
  "bare mud wall behind" removes windows; for two people name them by looks and side ("on the left the moustached man
  Jethu"), left person first in "chars"; say where BOTH hands are; "both hands raised", not one, stops a third hand.

## 25 Dec 2026: the zoom cut off heads (purono_rannaghar check build)
- "focus" height only acts when zoomed in and never reaches the edge, so standing people lost their eyes and dishes fell
  below the frame. Set "cy" (0 = top edge, 1 = bottom) and the same "crop_fy" on a shot: people 0-0.35, food 0.6-1.
- Before every painted build run `python tools/longform/framing.py NAME` (8 s) and look at the sheets: first and last
  frame of every shot, instead of finding it after a 75-minute build.

- **25 Dec 2026, modern things in the background.** The review of purono_rannaghar's check build at full size found overhead
  wires, a wristwatch, a wall pipe, a stove chimney, glazing bars in a village window and hills in flat Bengal. The picture
  review had looked at people, hands and food, not at walls, windows, wrists and the horizon: check those four places on every
  picture. Fixed free with OpenCV instead of repainting; retouched files go in `tools/longform/retouched/EPISODE/` and
  `fill_from_sheets.sh` puts them over the cached ones.

## 25 Dec 2026: painting a 1970s story (choruibhati)
- "winter" in a prompt puts snow in Bengal: write "mild dry sunny January day, green trees". "bonnet open" lifts the cab roof; leave it out.
- One raised hand plus an undescribed second arm gives three arms: say what both hands do. A named person needs its `chars` entry, or the clothes change.
- Heads are cut at the default framing: for waist-up pictures set `cy` 0 to 0.2, and check with framing.py before the build.
- Real archive pictures (archive_frame.py) need zoom about [.82, .85] with cy .5 and crop_fy .8, or the head and the Bengali label are cut
  (saban_shampoo's first upload). framing.py now shows the archive picture itself. Lanes must be bhoot, food or history (tested).

## 2026-12-25 (night) · Ice thumbnail research: 21 real thumbnails, winners beside losers
- Same story, same month: every "huge ice block + sailing ship + America/1833" thumbnail stayed at 95-889 views (9 of 9), whatever its
  art style. Ours (three people looking at a block, "কলকাতায় এত বরফ!") is in that group. States a fact; asks nothing.
- The two ice videos that did better open with a claim that sounds impossible: "মাঠে বরফ চাষ হতো!" 246k in 2 weeks (night blue, one lit face,
  lantern, ice in hand; Hooghly ice fields, not the ship) and "বরফ কোন গাছে ফলে?" 22k.
- Bengali winter/old-days hits (0.16-1.36M): dark or cold blue beside warm light, one clear human feeling, 2-5 huge words; not cream on cream.
  Views also depend on topic, title and channel size: this is a pattern, not proof.
- Rule: before a thumbnail, line up the rivals on the same story and avoid the group that failed; take the strangest TRUE line
  of the script (here "পুড়ে গেলো!", said on touching ice) as the words.

## 26 Dec 2026: painting a 150-year-old village at night (sheeter_raat), six rounds
- The style line touches every picture: "winter air" and "lamp light" there put snowy glass windows and electric lamps in most of them.
  Keep the style line to medium and colour only.
- Set the place per shot with `"place"` (replaces paint_setting for that shot): indoors "smooth plain mud walls without openings",
  outdoors "the horizon is one straight low line of dark trees" (without it: hills). Night fields: leave "green" out, or daylight comes back.
- Light: "a small open clay saucer with a tiny oil flame", never "lamp". Kantha: "thin soft old white cotton with rows of small red running
  stitches"; "patched" turns into crochet. Wide night skies can bring a crescent moon: brush it out in `retouched/`.
- Framing: things on the floor (lamp, bed, pot, stove) need `crop_fy` 1 and `cy` .95; a face high in the picture needs .15 to .4. A push-in
  that starts low cuts heads at the END of the shot: look at both frames in framing.py.
- framing.py also lists holds over about 7 s: paint the third picture before the build, not after.

## 26 Dec 2026: what the owner means by "sepia" (ice thumbnail)
- Not a yellow sky, and not black-and-white: a realistic old photograph. Take the yellow cast out of the light parts, fade the colours by about
  a third to a half, keep soft brown in the shadows, keep the one cold or bright object in colour (`thumb_tools/ice_oldphoto.py`).
- Greedy-ghost layout for funny food ghosts (2.18M rival): ghost big and eating, a heap of the food in front, shocked family beside it, bright kitchen.
- Applied the same day to kitchen, soap and picnic: always start from the colour painting (kept as `thumbs/<ep>/colour_a.jpg`) and fade it with
  `thumb_tools/oldphoto.py`; never tone the whole picture brown. Sky, water and white cloth must read as neutral.

## 26 Dec 2026: how new Bengali channels really start (184 channels created since August; tools/research/channel_starts.py)
Sample: 10 searches in our field, top-viewed AND newest. Views are today's totals; deleted uploads are invisible; the sample leans to winners.
- Ordinary channels (found only by the newest-first search, n=61): first long video median 118 views, 4 of 61 passed 1k, none 10k. Best of
  their first nine: median 413; 7 of 61 passed 3k. Our best (feast, 3,020) is in that top group. All 27 channels with a 10k+ FIRST video were in
  the most-viewed sample: "success from video one" is real but is what one sees when looking at winners.
- Of 71 channels with a 10k+ video, 56 got it within their first five long videos: small channels do get shown when the topic lands.
- After a first 50k+ hit the next five videos beat the five before it in 14 of 18 channels (middle ratio 3x). Not automatic: Lukano Atit had
  about 45 flops, then 704k, then mostly under 3k. (First written here as "a hit does not carry the channel", from that one channel: wrong.)
- Each channel compared with itself (109 history-style channels, 1,893 videos): everyday-life topic better in 22 of 30 (2.0x), a number of
  years in the title 30 of 42 (1.9x), 10+ minutes 27 of 44 (1.3x), 12+ minutes 26 of 38 (1.45x). Weak: posted before 1 PM 27 of 42 (1.5x).
  No clear effect: 6-8 PM, weekday, emoji, "!", question titles, English words. These are links, not proven causes.
- Uploads a week: channels with 2-4 had a 10k+ video most often (77%), 7+ least (27%). About half a channel's views come from its best video.
- A typical channel here gets one subscriber per about 370 views (we: 480), so few subscribers at our size is normal.
- Topic decides more than craft. Videos of these channels, 10 Nov-23 Dec, share passing 10k / 100k (all: 22% / 11%): winter 38/21, train 39/17,
  day in the life 38/15, old Calcutta 36/9, food 29/14, wedding 23/13, runner and post 23/4 (median 600), ice only 3 videos (best 22k).
  The runner and ice were our weakest topic choices. Soap/shampoo: 199k in 4 days for a channel with about 600 subscribers (22 Dec).
- The same words repeat among hits: "N বছর আগে ... ছাড়া/ছিল না ... কীভাবে". Fresh copies fade: the winter hits were posted 2-9 Dec, a 20 Dec one has 43k.
- 10-20 minute history videos passed 10k more often than 8-10 minute ones (24-26% v 16%); no proof of cause.
- Our own faults: 6 of our 10 public long videos are ghost stories, mixed in between history (mixed audience; inference, not proven); the feast promised 800 years ago and opened in 1955 Kolkata (52% gone
  at 10%). RULE: the first picture and first sentence must show exactly what title and thumbnail promise.

## 26 Dec 2026: being early - seasons, Hindi leads, frequency, hour, length (tools/research: lead_search.py, refresh.py, channel_starts.py)
- **Season = searches, not weather.** YouTube searches in West Bengal by month (Google Trends, 5 years): winter peaks in NOVEMBER, picnic 25-31 Dec, pithe and
  Gangasagar 8-14 Jan, Saraswati Puja in its own week, AC climbs in March and peaks in April, kalbaishakhi and mango April-May, hilsa August.
  Bengali winter-history videos: uploads of 2-13 Dec hit; the 50 of 14-26 Dec have a median of 110-240. Old hits still collect the winter audience.
- **Hindi often leads Bengali.** First Hindi hit to first Bengali hit: night 9 days, inn/hotel 10, winter 11, pilgrimage 13, soap 33, kitchen about 40. Bengali was
  first with the wedding feast and the zamindar's day. So check Hindi every week. Hindi flops exist too (soap: 1 hit, then 10+ copies near 1,000).
- **A theme stays open, a title does not.** Copies with the same title die (night in the village: 323k, its copy 984; 1826 hotel: 367k, copies 2,890 and 253).
  Share of new tries passing 10k: weeks 1-2 after the first Bengali hit 46%, weeks 4-5 about 21% (small numbers).
- **Length:** same channel, within 10 days: 10+ minutes beat under 10 in 95 of 154 channels (1.2x), 12+ beat under 12 in 84 of 133 (1.3x). 15-30 v 8-12: 51 of 86 (1.3x).
- **Release hour matters little:** 1-5 PM beat 5-9 PM in 77 of 129 channels (1.17x). Weekday: no clear effect. views-watch.yml measures when they watch.
- **Pace:** channels with 2-4 uploads a week: 86% have a 10k+ video, 43% a 100k+; 7+ a week 38% and 12%. But daily works where every video is good
  (অতীতনামা, 7 a week, 23 of 58 over 50k). Within a channel the gap changes little: 1.5-3.5 days 1.07x, daily 0.91x. Links, not proven causes.
- **Budget decides pace x length:** 121k ElevenLabs credits a month = 3 videos a week of 13 minutes (~105k), or one a day of only 6 minutes.

## 27 Dec 2026: thumbnail colour tone of the "N years ago" field (tone of 310 saved thumbnails, 6 of them old-train videos)
- 100k+ videos (51) v under 2k (114): lightness 42 v 47, strongly coloured area 9.6% v 11.6%, yellow in the light parts 24 v 28. The field as a
  whole is muted, earthy or black-and-white with bright lettering. The gap between hits and flops is small and other things differ too: the tone
  makes a video look like it belongs, it does not make it a hit. No old-train video in the sample passed 20k with history as its subject.
- Our first train thumbnail was the outlier (lightness 66, 24% strong colour: sunny, modern). Now 53 and 8%.
- Tool: `drafts/2026-12-25/thumb_tools/oldphoto_dark.py` for bright paintings (sky neutral, people and engine lifted), then `"grade": "soft"`.
- Vehicles: check that every wheel stands on its rail or road and that the track runs at the same angle as the engine (owner, 27 Dec: "off the track";
  redrawn with `thumb_tools/rail_track.py`).
- A track, road or river must also run on into the distance, never stop behind the vehicle (owner, 27 Dec).
- A train picture shows its carriages, not the engine alone (owner, 27 Dec; added with `thumb_tools/rail_cars.py`, run after `rail_track.py`).
- Old-photo tone also means low contrast and gentle colour: no near-black shadows, no strong skin or red (owner, 27 Dec: "contrast and
  saturation too high"). Run `thumb_tools/soften.py` after `oldphoto_dark.py`; target: contrast (L sd) about 19, 95th percentile colour about 26.

## 27 Dec 2026: vidIQ connector tried on the January topics (free plan, 150 credits, next refill 8 Jan; 8 paid lookups = 40 credits)
- Works for Bengali: `vidiq_trending_videos` with a Bengali `titleQuery`, `videoTitleLanguage: "all"`, `subscriberCountMax: 50000`, `videoPublishedAfter`.
  Returns days-old rivals with views and channel size, but pads the list with unrelated videos. Outliers has no Bengali, Hindi works. Keyword search is
  no use for our phrases (nearly all "<750"). It does not show failures, so it cannot replace our own tries/hits count.
- 9 of the 14 rival videos checked were already in our files. New to us: Nawab's poison taster 97k (21 Dec, 846 subscribers), Bapuji cake 60k (20 Dec, 203),
  roof-beating songs 18k in 17 h (26 Dec), Darjeeling 100 years ago 23k in 1.5 days (25 Dec), Hindi rain and flood 100 years ago 324k (9 Dec).
- Village without electricity: the 78-subscriber copy of 24 Dec is at 94k: topic stronger. Village market: 44k from a channel vidIQ lists at 10
  subscribers (23 Dec): one hit against the "not now" verdict, recount. Winter night of 24 Dec: 67k, so late winter videos are not all dead.
- Nothing found for the groom's party since 10 Dec or for a Gangasagar history (only a 2027 travel guide, 14k in 18 h): absence here is weak evidence.
- Use: one or two lookups a week for the open slot. No paid plan.

## 27 Dec 2026: whole plugin list reviewed (do not repeat without a new need)
- Read: the two published lists (2,425 different plugins, lists dated 16 and 18 Dec): every name, plus the descriptions of the 317 that
  touch video, pictures, voice, social posting, research or token cost. The live catalogue is newer and only searchable, so it was sampled.
- Result: nothing to install. Picture, video and voice plugins resell paid models; YouTube numbers and memory are already in our own code.
- Worth using, already connected: vidIQ `vidiq_video_transcript` (5 credits, returns full Bengali with times) and vidIQ's
  Facebook Pages posting (0 credits per post; NOT tested; needs the owner to connect the Page). Backup for Facebook: Upload-Post free
  plan (10 uploads a month, says it covers Facebook; not tested).
- The free yt-dlp route used by the video-watching plugins offered no Bengali original captions for the video below, only "English (Original)".
- Picture test, 27 Dec: 2 pictures through the ElevenLabs connector (190 credits in all). Hands, faces and period clothes came out right in the
  one viewed at full size (two people grinding soap nuts). Video there: 1,454 to 14,003 credits a clip (estimates). Owner: too expensive.

- Thumbnail check, 27 Dec (owner sent c4BXY4GyCYY, bright cartoon, 12.5k views): the same channel's five hits (174k-370k) are warm, dark, realistic scenes
  with lamp or fire; the weak one is the bright cartoon (topic differs too, so not proof). On our winter subject the 67k video (PYfaWaYbBos) shows
  problem and answer at once ("লেপ ছিল না, ছিল কাঁথা!"); ours shows only comfort, no cold. One alternative (sheeter_raat t9) is to be painted 28 Dec;
  decide 30 Dec from impressions and click rate. Early views: winter 7 at 2.5 h; kitchen 5 at 1.5 h, 23 at 7 h, 41 at 27 h; feast 214 at 29 h.
- Why the 1.4M winter video beat ours (transcript read 27 Dec; aSrAzLHHjwI, 15.1k subscribers, uploaded 12 Dec; ours 27 Dec, 13 views at 8 h):
  (1) timing: we came after the wave, see "being early"; (2) title = danger ("কতটা ভয়ংকর"), thumbnail = one hard fact with frightened faces (five under one
  kantha), ours = comfort; (3) it opens inside a Bengal hut in 1855, asks the title's question at 0:25 and promises one answer (the biggest "heater", still in
  your kitchen) paid at 8:34 (rice); ours opens in a novel set in Bihar. That channel's own median is ~800 views, so it is one of three hits in 52.
  RULES for January: open inside the title's scene; ONE promised answer kept for the last quarter; thumbnail shows the problem, not the comfort.
- Winter thumbnail changed to c on 27 Dec 21:00 UTC (13 views before; owner: "Follow the successful video and do like them"): frightened faces, cold blue night,
  shiver lines, number + brush lettering (thumb_tools/night_brush.py). Old one had bangles on the widow and a sweater: check thumbnails like any picture.
  Compare impressions and click rate from 28 Dec; leave it alone until 30 Dec evening at least.

### What the 94k village-night video does (qdWoQFjQukA, 78-subscriber channel, about 16 min), from its transcript. Structure only, never copy.
- 0:00 puts the viewer inside the night (no phone, no switch, one kupi), then three questions (illness, snakes, how people had fun).
- 0:38 promises two payoffs: one person met midway (the chowkidar, 7:39) and one for the very end (how the night songs were saved, 12:19).
- One invented family carries the whole night from dusk to dawn, and the video says openly that the family is fictional.
- Speaks to the viewer with a "ভাবুন তো" question about every two minutes (7 times); one tense stretch (the child's fever, 8:55 to 12:01).
- Ends on today against then, without calling the past golden, and asks for the oldest night story heard from grandparents.
- One video is one example: read two or three more hits before treating this as a pattern.

## 2026-12-27 — Weekly pipeline review #2 (20-27 Dec; scheduled task, run on Sonnet 5.5: the owner's rule asks Opus 5.6 medium, a session cannot switch itself)
- **Repaints**: prothom_rail 6 commits touching its pictures (#399, #401, #402, #403 and two earlier), sheeter_raat/sheeter_try 3-4, saban_shampoo 3. paint-episode.yml: 40+ runs,
  all green, 0-9 min. The first-train rewrites show the pattern: groups and counts the painter loses ("passengers", "three horse carriages in a row", "children", "a boat with one boatman"
  became exact counts, side views and one empty wide shot), plus period slips (lamps for candles, modern office wall). Existing shared rules (PERIOD, NO_MOON, ONCE) held: no moon/hills/tap repeats this week.
  **Change**: `images_cf.prompt_risks()` prints a WARNING at paint time for unnumbered groups and 3+ figures or vehicles in a prompt (advice only, blocks nothing; 113 of 1,408 existing prompts match);
  test in tests/test_prompt_rules.py. Use the warnings when writing a prompt, before the first paint, not after the review.
- **Builds**: longform-daily.yml 40-78 min when it builds (one 90), 1-2 min when nothing is ready; almost all time is "Make and upload the episode" (52 min on 27 Dec; model download 50 s, packages 33 s, nothing worth cutting).
  Failures: 27 Dec 01:37 prothom_rail, upload check "t2 changed since review": correct, the picture was repainted after its review; the next run (02:36) passed after re-review. 25 Dec 05:22 `KeyError: 'nostalgia'` and 23 Dec `card_t` None were fixed the same day. No check weakened.
- **Cloudflare** (cf_usage.json, period from 19 Dec): 21.9k, 37.7k, 29.6k, 8.4k, 38.4k, 52.4k, 99.5k, 37.8k, 37.1k (27 Dec so far). Overage over the free 10k/day = 274k neurons = $3.02 + $5 plan = about $8.02 of the $10 limit
  (the task text says $7; RULES.md says $10 since 25 Dec). Code cap 432k overage: 158k left, about 5 days at the 31k/day average. Painting stops about 1-2 Jan unless repaints slow; the period resets on 19 Jan. Fresh episodes fit in the free 10k; repaints cost.
- **ElevenLabs** (estimate, ~1 credit per character): built this week dak_harkara_raat 5.1k, choruibhati 5.6k, sheeter_raat 5.8k (rebuilt three times, changed scenes only), prothom_rail 5.7k = about 22k plus retakes. About 4 episodes a week = 90-100k a month, inside 121k. Half price via the connector until 31 Dec.
- **Queue**: owner_ok.txt is empty, every owner-approved episode is published (18 on published.json). Waiting for the owner's OK: harano_khabar and alu_lonka_age (greenlit and reviewed). 24 names in queue.txt are old, not the evidence-based plan of 26 Dec. The writer has produced no new script in 7 days; the next video needs a topic and title approved first (RULES 9a).
- Note: `python -m pytest -q` needs opencv (`pip install opencv-python-headless`) in a fresh session.

## 28 Dec 2026: the picnic video was taken down for poor pictures (owner)
- What was wrong: the lorry changed in every scene, European-looking faces, wide laughing, bindis on men, bare trees, hills, a yellow
  tone, mangoes in winter, paw-like footprints, food like popcorn. Each picture had been passed alone and in a hurry.
- What fixed it: one lorry reference (`props`), portraits checked first and kept in the repo (`char_img`), prompts rewritten.
- Prompt lessons (klein 4B): "winter" paints bare European trees; "in shawls" paints hooded peasants (say "bareheaded Bengali men
  ... medium brown skin"); naming what you do not want paints it; a "faces" clause in the style puts strangers into empty scenes
  (now dropped there in code); an eleven-year-old needs "tall slim, long arms and legs" or comes out as six; an old woman seen
  small or in side view needs "sari down to her ankles, grey bun" or turns into a man.

- 29 Dec 2026: a build repainted 77 approved picnic pictures (about 14,600 neurons wasted) because the prompt notes beside them were older. `images_cf.approved()` now keeps any picture whose exact file is in reviewed/<episode>.json, and daily.py stops before painting when the set was reviewed.

## 31 Dec 2026: titles shortened (owner: "in many cases it's too long")
- Limit now 65 characters, aim 40-60; in the gate, the writer's rules, release.py and tests/test_titles.py. All titles live in `titles.json`; `release.yml` action=titles sends the changed ones.
- Cause: the writer's own rule asked for 45-85 characters plus a tail. Our 146-video count shows no length effect on views (78 vs 84), so do not credit or blame length alone.
- Compare impressions and CTR before/after 31 Dec for these public videos (old title -> new):
  - saban_shampoo: কলকাতায় ছিল শ্যাম্পুর গলি, অথচ শ্যাম্পুই ছিল না! ১৫০ বছর আগে বাঙালি স্নান করতো কী দিয়ে? -> শ্যাম্পুর গলি ছিল, শ্যাম্পু ছিল না! বাঙালি স্নান করতো কী দিয়ে?
  - prothom_rail: রেললাইন তৈরি, রেলগাড়িটাই নেই! ১৭২ বছর আগে বাংলার প্রথম ট্রেন তবু ছাড়লো কীভাবে? -> লাইন তৈরি, রেলগাড়িটাই নেই! বাংলার প্রথম ট্রেন ছাড়লো কীভাবে?
  - choruibhati: পরপর তিন বছর একই জায়গায় খারাপ হলো পিকনিকের লরি, সন্ধে হলেই স্টার্ট! কেন? | ১৯৭৪-এর গল্প -> পিকনিকের লরি পরপর তিন বছর একই জায়গায় খারাপ হলো কেন?
  - dak_harkara_raat: ১০০ বছর আগে বাঘের জঙ্গল পেরিয়ে চিঠি পৌঁছত কীভাবে? | ডাক হরকরার একটা রাত -> ১০০ বছর আগে বাঘের জঙ্গল পেরিয়ে চিঠি পৌঁছত কীভাবে?
  - sheeter_raat: গায়ে লেপ নেই, কম্বলও নেই! ১৫০ বছর আগে শীতের রাতে বাঙালি ঘুমোতো কীভাবে? -> গায়ে লেপ-কম্বল নেই! ১৫০ বছর আগে শীতের রাত কাটতো কীভাবে?
  - purono_rannaghar: ১০০ বছর আগে গ্যাস-ফ্রিজ ছাড়া বাঙালির রান্নাঘর চলতো কীভাবে? | হারিয়ে যাওয়া রান্নার গল্প -> এক বেলায় ৩৫ জনের রান্না! ১০০ বছর আগে ঠাকুমারা পারতেন কীভাবে?
  - borofer_jahaj: ফ্রিজ ছিল না, তবু ১৮৩৩ সালে কলকাতায় বরফ এলো কীভাবে? পথে সব গললো না কেন? | Bengali History -> ফ্রিজ ছিল না, তবু চার মাসের পথে সব বরফ গললো না কেন?
  - biyer_bhoj: রসগোল্লা তখনও জন্মায়নি! আটশো বছর আগের বিয়ের ভোজে পাতে পড়তো হরিণের মাংস 😮 | Bengali Food History -> রসগোল্লা তখনও জন্মায়নি! আটশো বছর আগের বিয়ের ভোজে হরিণের মাংস
  - paan_itihas: ভাত খাওয়ার পর বাঙালি কেন পান খায়?… ঠাকুমার পানে লুকোনো ছিল ৪৪ বছরের এক গোপন কথা 😢 | সেকালের গল্প -> ঠাকুমার পানে ৪৪ বছর ধরে কী লুকোনো ছিল?
  - pithe_bhoot: রাতে চল্লিশটা পিঠে, সকালে তিরিশটা! কড়িকাঠে ছোট্ট পায়ের ছাপ কার? 👻 | Bhuter Cartoon -> রাতে চল্লিশটা পিঠে, সকালে তিরিশটা! কড়িকাঠে পায়ের ছাপ কার?
  - boba_dhora: মাধ্যমিকের আগের গরমের ছুটি… রাত দুটোয় ঘুম ভাঙতেই বালিশের পাশে বসে কে? 😨 | বোবায় ধরা | Bhuter Golpo -> রাত দুটোয় ঘুম ভাঙলো, কিন্তু শরীর নড়ছে না! | বোবায় ধরা
  - shankhachunni: বিয়ের চার দিন পর পুকুরঘাটে দু'জন… জলে ছায়া পড়ল একজনের 😨 | শাঁকচুন্নি | Bhuter Cartoon -> চার দিন ধরে যে নতুন বউ বাড়িতে ঘুরছে, সে কে? | শাঁকচুন্নি
  - kanabhulo: কুড়ি মিনিটের চেনা পথ… সেই রাতে চারবার ফিরে এলো একই বটতলায় 😨 | কানাভুলো | Bhuter Golpo -> কুড়ি মিনিটের চেনা পথ, চারবার ফিরে এলো একই বটতলায়! | কানাভুলো
  - skondhokata: তিন রাত ঠিক দুটোয় দরজায় টোকা… বাইরে যে দাঁড়িয়ে, তার মাথা নেই 😨 | স্কন্ধকাটা | Bhuter Golpo -> তিন রাত দরজায় টোকা দিলো যে, তার মাথা নেই! | স্কন্ধকাটা
  - mechho_bhoot: ৭০-এর দশকে শীতের রাতে মাছ ধরা… ধরা হলো বারোটা, বাড়ি এলো একটা 😨 | মেছো ভূত | Bhuter Golpo -> ধরা হলো বারোটা মাছ, বাড়ি এলো একটা! | মেছো ভূত
  - nishir_daak: মাঝরাতে জানলার বাইরে বাবার গলায় ডাক… অথচ বাবা সে রাতে গ্রামেই নেই 😨 | নিশির ডাক | ভূতের গল্প -> মাঝরাতে বাবার গলায় ডাক, অথচ বাবা গ্রামেই নেই! | নিশির ডাক
- Lessons of 29-30 Dec: an idle session misses its checks, so read the daily report first on waking. A widow painted with a chain passed the first review: look at neck, ears and wrists of every widow. Paintings of vehicles: reuse the film's own checked picture for the thumbnail.
- ElevenLabs connector: ~5,000 Claude tokens a line, so only for a few lines; whole films go through the workflow.

## 31 Dec 2026: title limit now 50 (owner on a 63-character title: "too long, check")
- The first limit (65) was too loose: the title obeyed our rule and still failed the owner. Now 50, aim 32-45, in release.py, topic_gate.py, write_episode.py and the test.
  - saban_shampoo: শ্যাম্পুর গলি ছিল, শ্যাম্পু ছিল না! বাঙালি স্নান করতো কী দিয়ে? -> কলকাতার শ্যাম্পুর গলিতে শ্যাম্পুই ছিল না!
  - prothom_rail: লাইন তৈরি, রেলগাড়িটাই নেই! বাংলার প্রথম ট্রেন ছাড়লো কীভাবে? -> বাংলার প্রথম ট্রেন ছাড়বে, অথচ ট্রেনটাই নেই!
  - choruibhati: পিকনিকের লরি পরপর তিন বছর একই জায়গায় খারাপ হলো কেন? -> পিকনিকের লরি পরপর তিন বছর একই জায়গায় খারাপ!
  - gramer_raat: ছেলের গায়ে ধুম জ্বর! ১০০ বছর আগে গ্রামের মানুষ কী করতো? -> ছেলের ধুম জ্বর! ১০০ বছর আগে মানুষ কী করতো?
- Train: "engine went to Australia" not used, its sources are medium-low. Public titles over 50 stay until their data is read.

## 31 Dec 2026: six toes at 4:57 of the picnic (owner found it)
- How it passed: the review looked at four pictures per sheet, so a toe was about five pixels wide, and `mark_reviewed.py` took names without proof.
- Second look, one by one and zoomed, over all three waiting videos (232 pictures): picnic 8 more to repaint and 9 corners to mend; soap 2
  (an old man with three hands, a foot with six toes); train no wrong count, two small painter's signatures (s20b, s34) and a thin chain on the old woman in s32b.
- Changed: counts per person are required in code, `zoom_sheets.py` makes the views, `faults.json` keeps the ledger.
- FLUX klein gets hands and feet wrong most often in: squatting or cross-legged people, clasped hands, close-ups of feet, eating with the
  hand. Cover them, show them from behind, or frame from the waist up.

### What the full-size count found after that (30-31 Dec)
- Every picture with people in picnic, soap and train was counted enlarged. Picnic: a sixth finger on the driver's palm (s12), a second thumb on
  the grandmother's hand (s28), a rickshaw puller with a third foot (s29b). Soap: three hands (s10), six toes (s25), a stray third foot (s17), a widow's earring (s21). Train: no wrong count.
- Poses that failed: open palms to the camera, both hands round a plate, bare feet close up, squatting groups. Ask instead for a shawl over the arms,
  a plate standing on a stool, a view from behind, or the scene without people (sandals at the water's edge, the ash pit alone).
- Look at mended patches and picture corners enlarged as well: five earlier mends still showed a blurred rectangle.
- **Measured (village-night film, 64 people pictures counted at full size):** wrong limbs or fingers in 10 of 45 pictures whose prompt names a hand
  or something held (22%), in 1 of 19 without (5%). One film, so a strong hint, not proof. `images_cf.too_many_hands()` now refuses to paint a new
  film in which more than 35% of the people pictures name hands, feet or something held. Measure again with the next film and move the limit.
- "Hurricane lantern" came out as an electric bulb in 6 pictures: write "old iron hurricane lantern with a small yellow wick flame behind smoky
  glass stands on the floor", never held or hung.

## 31 Dec 2026: second full look at the village night
- A second look at the whole set found 9 more faults after the first review had accepted them: electric bulbs in doorways (4 pictures), a palanquin on wheels,
  modern rubber sandals, a boy whose body was folded wrongly, a third hand at a gate, quilt pattern painted on a hand. Look at every picture again after all repaints.
- Age drifts: "small son" gave a baby once and a boy of 14 once. Write the age and size ("little son of six, carried high against his chest").
- Night bulbs: darkening the lamp leaves a visible bulb shape once the build lifts the shadows (`night_lift` in make_short.py). Always judge a mended night picture after that lift.

## 31 Dec 2026: sound, end card, first seven-day result
- Checked our films against ElevenLabs' sound-design tips (their own marketing, no view numbers). Three gaps were real: most scenes had
  no place sound at all (56 of 64 in the village night), every effect had one recording, and the prompts named no material or place.
  New: a film never plays the same recording twice the same way (`bvg/score.py` `sound`), beds `hut_night` and `morning`, `take` for one
  exact recording, and `night_spots` in an episode to keep stray jackals out where jackals tell the hour.
- Real price of a sound effect: 11 credits a second (44 for 4 s, measured), not the 40 one ElevenLabs page says; seven new sounds cost 495.
- Place sound belongs to scenes that happen somewhere. Scenes that explain figures or books stay with music only, so the bed never drones.
- End card: soap and picnic still carried the old line. The default is now the owner's line; read the end card in every review.
- Wedding feast after 7 days: 20,705 impressions, 4.8% clicked, 3,146 views, about 30% watched. Home feed gave 96% of the views.
- Winter night: clicks fine (4.6-4.9%) but only 15-19% watched, half of the kitchen film (34-37%). Look at its opening and pace.

## 1 January 2027: what the finished groom's party film showed that the single pictures had not
- Every picture had passed at full size, yet the built film cut heads off in nine shots (also in the opening shot), because `cy` was set low
  for a pot or a snake. Run `framing.py` on all shots BEFORE the build and look at the first and last frame of each; a person in the picture
  decides the crop, the object comes second.
- Objects need counting too: a pair of scissors had three finger rings, a hookah had two stems, two snakes touching looked like one with two heads.
- Signature removal: crop the edge away. Copying ground over it once copied a piece of arm and made a third arm. Look at every retouched picture again.
- The animated birds (thick black strokes) are off: crude on a painted sky.

## 2 January 2027: Puri pictures, day-2 result of the runner
- Runner after two days: 387 impressions, 4.7% clicked, 83 views, about 24% watched. Title and picture do their job; the film does not hold people.
  Three films in a row (feast 30%, winter 11-21%, runner 24%) lose viewers, so the next experiment belongs to the first minute, not the thumbnail.
- Steamer cabins: a palanquin without its carrying pole reads as a ship's cabin. Show one straight bamboo pole in every picture that must say "palki".
- The painter cannot straighten a bent pole by being asked (two tries failed). Take a straight stretch and lay it in by hand.
- An edit that removes a mark can make a face 15 years younger. For one dot, paint it out by hand and keep the face.
- Take `thumb_art` out of the episode once the thumbnail is finished: unused drafts count as unreviewed pictures and stop the build.
- **Backgrounds (found in the finished Puri film):** a street of 1850 had an electric pole with wires, the walkers' road two more poles, a roof an
  aerial, two landscapes a ridge like hills, and blurred people behind a face wore trousers and a hat. Every one had passed "full size". New
  step: `python tools/longform/background_sheets.py EPISODE PICTURE_DIR OUT` enlarges the sky, horizon and far street of every outdoor
  picture; look at each sheet for poles, wires, aerials, hills, tyre treads and modern clothes before marking the pictures reviewed.
- A documentary no longer needs a title card: that one setting stopped the upload after a complete 75-minute render.
- 2 Jan 2027, second pass over the Puri backgrounds (half-size strips, four pictures a sheet): 8 more faults in pictures already marked reviewed: hills (2), an island,
  cables on house walls, modern passers-by (2), red in a widow's parting, a pole through a face. An edit repaint shifts or bends trunks by a few pixels, so paste only
  the repaired area and keep the original trunks, poles and people on top.
