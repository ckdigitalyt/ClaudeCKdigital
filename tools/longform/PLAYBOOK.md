# গল্পজানলা — autonomous operating playbook

The owner handed the channel over to be run autonomously ("full control"). Every review session follows this file.
Goal: as many views and subscribers as possible over the coming weeks, by honest means.

## What runs by itself
| When (IST) | What | Where |
|---|---|---|
| 09:37 daily | picture review gate: paint the next episode, check every picture at full size (checklist below), fix and repaint, list it in `approved.txt`, build, check frames, then hand the owner the private link | scheduled task "Golpo Janla picture review gate" (Sonnet) |
| 13:11 daily | fallback build: only an episode listed in `tools/longform/approved.txt`; uploads PRIVATE (hold mode) with its Shorts; nothing goes public until the owner confirms (`release.yml`) | `.github/workflows/longform-daily.yml` → `tools/longform/daily.py` |
| 20:40 daily | apply `tools/longform/ops.json`, write `reports/latest.md` + `reports/DATE.json` | `.github/workflows/channel-report.yml` → `tools/longform/report.py` |
| 21:07 daily | post comments that waited for videos to go public | `longform-comments.yml` |
| Saturday 14:17 | write episodes so 7 are queued | scheduled task "write next week's scripts" |
| every 2 days 22:23 | review (this playbook) | scheduled task "Golpo Janla review" |

## How YouTube decides who sees a video (the model every decision uses)
1. **Every video is tested on a small seed audience** (Browse/home, Suggested, Shorts feed). If those viewers click
   and keep watching, the audience widens in steps; if not, the video stalls. New channels get small seeds for the
   first weeks, so early growth is slow and lumpy, then one video "catches" and lifts the rest.
2. **Click × satisfaction.** Click-through (title + thumbnail) earns the impression; watch time, average view %
   and what viewers do next (watch another video, subscribe, return) decide whether YouTube keeps showing it.
   A clickbait title that the story does not pay off lowers satisfaction and kills reach. So packaging must be
   strong AND honest.
3. **Audience match, not topic.** YouTube shows a video to people who watched similar videos. A channel with one
   clear identity (Bengali ghost/horror audio stories) gets found faster than a mixed one. Mixing in another
   series costs reach until each series has its own viewers.
4. **Session time.** Videos that lead into more watching (series playlists, related links, a binge of similar
   stories, long compilations people play at night) are favoured in Suggested.
5. **Shorts are a separate feed**: judged on viewed-vs-swiped-away in the first second and on completion/loops.
   They bring discovery and subscribers, rarely direct long-video views; a Short that ends on an open question
   with "পুরো গল্প" in the comment/description is the bridge.
6. **Early signals matter.** The first 24–48 h of a long video (from subscribers and returning viewers) set the
   seed result, so a steady publishing rhythm that trains returning viewers matters more than volume.
7. **Search is long-tail.** "ভূতের গল্প" / "bhuter golpo" is saturated; specific searchable phrases (the creature's
   name, "রেলগেটের ভূত", "গ্রামের ভূতের গল্প") in title, first description lines and tags win slowly but forever.

## What the fastest-growing Bengali story channels show (researched 2026-12-18; live data in reports/competitors.md)
| Channel | Started | Result by 18 Dec 2026 | What wins |
|---|---|---|---|
| মনের ভূত (Moner Bhoot) | 14 Nov 2026 | 42.9k subs, 14.6M views, ~450k views per video | flat cartoon, one recurring child hero; titles "nostalgic family moment… one countable impossibility 😨" |
| ROOTS বাংলা | 31 Oct 2026 | 30.1k subs, 4.6M views | bright retro-comic posters; history curiosities (pirates, thugs, food history); big outliers, many flops |
| হারানো পথ | 25 Nov 2026 | 4.9k subs, 1.4M views | ink-line comic style; old journeys and pilgrimages with a year |
| কথার শিকড় | Dec 2026 (old channel, new content) | 2.4k subs, 0.77M views | painterly; "how Bengalis lived without X" (no fridge, no electricity, dak-harkara) |
| সেকালনামা | 15 Nov 2026 | 17.8k subs, 3.5M views, 50 videos (~1.5 a day) | Kalighat-pat paintings; "a day in the life" history (জমিদারের একদিন 1.2M) then 24 follow-ups in the same world; sources and "শোনা যায়" notes in every description; long plain titles, no emoji |
Lessons, all already built into the writer rules:
1. **Ghost stories are the biggest prize.** The one ghost channel got 3-10x the views of the history channels.
2. **One title shape wins for ghost stories:** an everyday childhood or family moment, then ONE countable or
   visible impossibility ("এক লেপে পাঁচজন, পা ছ'জোড়া" 2.2M). Moner Bhoot found it on day 13 and has used it on
   every video since, which raised its typical video from ~150k to ~450k. Use the season (winter now).
3. **One look on every thumbnail,** bright and readable: 2-3 huge words, the impossible detail shown and
   numbered. Ours were the darkest of all (mean luma 53 vs 71-129); thumbnail.py now lifts shadows.
4. **Sound:** scene sound beds (crickets, frogs, rain, wind, water) and story effects (knock, owl, jackals,
   footsteps, heartbeat, thunder) are now part of every episode ("amb" / "sfx" in the episode JSON).
5. **Shorts are minor for all four** (mostly 2k-15k views; long videos 100k+). Long videos are the engine.
6. **Series in parts** (Moner Bhoot's 3-part নিশির ডাক: 1.7M, 0.7M, 0.5M) bring binge viewing.
7. Comments show many Bangladeshi viewers (নানা বাড়ি, পানি): keep vocabulary understandable on both sides.
8. **Double down on a winner, briefly** (সেকালনামা, re-checked 19 Dec): after জমিদারের একদিন (1.25M) they made
   about 35 zamindar/babu videos. The first week rode the hit (median 87k); after that the median fell to about 6k
   and only follow-ups with their own strong hook passed 60k. When one of ours gets ★ (2x the channel median),
   queue 1-2 follow-ups in the same world within a week, each with its own conflict; never a run of 20.
9. **"A day in the life"** of a vanished role (জমিদার, ডাক হরকরা, পালকি-বেহারা, কবিরাজ) is a top sekal format.
10. **Trust for history:** they list sources and say what is hearsay or invented ("শোনা যায়", "কাল্পনিক
    পরিবার"). Our sekal descriptions now end with a "দ্রষ্টব্য:" line saying the same.
11. Sekal titles there are long plain sentences of vivid concrete details, no emoji ("রুপোর থালায় একান্ন পদ
    সাজিয়ে জামাইকে খাওয়াতেন শাশুড়ি…"). Test sekal titles without 😢.
12. Their recent 25-minute videos get fewer views per day than their 10-minute ones; keep ours at 8-9 min.
Art is a signature for each: Moner Bhoot flat cartoon, সেকালনামা Kalighat pat, হারানো পথ ink comic. Ours must
be distinct from all of them (the style test weighs this).
Do not copy their signature phrases ("৯০-এর দশকে"), characters or art style: being a visible clone loses viewers
and invites reports. Take the principles, keep our own painted look.

## Strategy that follows from it
**Diagnosis 22 Dec 2026 (first week, 219 views, 5 subscribers).** YouTube did test us: 75 of the views came from
Suggested, next to the big ghost channels. Those viewers left fast: on both measured ghost videos 35% were gone by
0:25 and 55-64% by 0:50 (Suggested viewers kept 17-30% average; subscribers 50-100%). A video that loses most of its
Suggested viewers in the first minute is not shown again. Click-through is not measured yet (Reporting API job
added 22 Dec; numbers in the report after ~2 days). The cause is the first minute, not the topic: the cold open
works, then the story steps back into calm setup (a title card, "seventy years ago…", the household) while one
picture stays up 9-12 s. Fixes made: the writer's first-minute rules (write_episode.py: tension in every scene
before 1:00, first eerie event before 0:50, 2-3 on-screen word callouts) and the build's opening pace
(build_episode.quicken: no picture longer than ~4.5 s in the first 75 s). Check the retention table in
reports/latest.md after every release: the target is 60%+ still watching at 10% of the video.
- **Ended 26 Dec 2026: one subject only, no ghost stories for now (RULES.md, "What we publish and why").** Old text:
- **Two lanes from 23 Dec 2026 (owner approved): ghost stories and Bengali food history.** The ghost-only rule
  (22 Dec) is ended: the food-history video (biyer_bhoj, "রসগোল্লা তখনও জন্মায়নি!…") made 214 views in its first
  day, 3x our best ghost video's five days, and ROOTS বাংলা's biggest videos are food history too. Food-history
  episodes are series "sekal" with the title label "| Bengali Food History": a real food or custom of old Bengal
  told through one family's day, a surprising then-and-now fact in the title's first 40 characters, honest about
  what is hearsay (the "দ্রষ্টব্য" line). Alternate the lanes; the next two episodes are food history. The ghost
  lane's test is boba_dhora (bright thumbnail, animation, fast first minute): if after 3 days its CTR and the
  share still watching at 10% are clearly better than the older ghost videos, keep that recipe; if not, rethink the
  ghost format before writing more of it. Other sekal episodes (no food) stay behind both lanes in the queue.
- **No Shorts for now** (owner, 23 Dec 2026): 18 Shorts brought about 200 views and no subscribers. channel.json
  "shorts": false stops rendering and uploading them; episodes still carry "short"/"extra_shorts" so they can be
  turned back on later. Revisit with the owner.
- **A recurring family for the ghost stories** (experiment 5 promoted): the same two or three children and their
  grandmother, with the same faces and clothes, in most ghost stories, so returning viewers recognise the show and
  binge it. Our own look and names; never a copy of another channel's characters or flat cartoon style.
- **Packaging is the main lever**: swap weak videos to variant B/C (rules below); learn which hook patterns win
  (a spoken line from the ghost? a child in danger? a number/countdown?) and write them into LEARNINGS.md.
- **Binge structure**: every description links the series playlist and 2 related stories; keep it.
- **Answer every genuine viewer comment** (warm, short Bengali, ask a follow-up question) via `ops.json`
  `{"reply_to": THREAD_ID, "text": "..."}`. Comments without replies are listed at the end of `reports/latest.md`.
  Never generic, never spam, never ask for likes/subs in replies.
- **Shorts**: the first second must already be scary or surprising; titles are a question or threat. If Shorts
  views per Short stay < 100 after 2 weeks, test Shorts that start on the most frightening frame.

## Experiments roadmap (run one at a time; record result in LEARNINGS.md)
1. **Weekly night compilation** (after ≥ 5 ghost episodes are public): one 35–60 min long video
   "রাতে শোনার ৫টি ভূতের গল্প | গল্পজানলা" made by concatenating the week's rendered ghost videos (the daily run keeps
   each video as a 7-day GitHub artifact: `longform-NAME-RUN`), new thumbnail from existing art, chapters per story.
   Long night-listening sessions are a large Bengali audience; build it as a workflow on Sunday and skip that day's
   extra Shorts to stay inside the 10,000-unit API quota.
2. **Publish time**: 19:00 IST now. If returning-viewer activity in the report peaks later, test 20:30 for a week.
3. **Title pattern test**: alternate weeks of "spoken line first" vs "situation + question" titles; compare 7-day views.
4. **Shorts opening**: start on the scariest frame vs the cold open; compare views per Short.
5. **Recurring child heroes**: if কানাভুলো (Minu and Bulu) beats the ghost median, bring the same siblings back
   in later ghost stories as a recurring pair (consistent faces and clothes = a recognisable channel).
6. **Two-part story**: once one ghost video clearly beats the rest, write a 2-part sequel; compare part-2 views.
7. **Length**: if average view % on 8–9 min videos is > 45 %, test 11–13 min episodes (more watch time per click).
Stop or reverse any change that lowers 7-day views per video over two comparable weeks.

## Review checklist (every 2 days)
1. **Health.** `gh api "repos/ckdigitalyt/ClaudeCKdigital/actions/runs?per_page=30"`: any failed run of the
   daily, report or comments workflow? Read its log (`gh api .../actions/runs/ID/jobs`, then the job's logs URL) and fix
   the cause in the repo. Check that `published.json` gained an entry every day and the queue has ≥ 4 waiting.
2. **Read `reports/latest.md`** (and older `reports/*.json` for trends). Note: analytics lag 1–2 days.
   Then `reports/competitors.md`: which competitor titles got ★ this week? Note new winning shapes or topics in
   LEARNINGS.md and steer `topics.txt` / writer rules toward the principle (never copy a title or story).
3. **Packaging swaps (the main lever).** For each long video 3–10 days old: if its views are below half the median of
   the other long videos of the same age bracket, or clearly the weakest of the last 5, switch to its next variant
   (B, then C) by appending to `ops.json`:
   `{"video": ID, "title": "<variant title from episodes/NAME_thumb.json>", "thumbnail": "tools/longform/thumbs/NAME/thumb_b.jpg", "why": "...", "done": false}`.
   At most 2 swaps per video, at least 3 days apart; never swap a video in its first 48 hours.
4. **Content mix.** Compare bhoot vs sekal (long views, avg view %, subs gained) over ≥ 6 videos each. If one series
   earns ≥ 2× the other for two consecutive reviews, reorder `queue.txt` toward it (up to 2:1) and tell the weekly writer
   through `tools/longform/topics.txt` order. Never drop a series entirely before 4 weeks of data.
5. **Retention.** If long videos' average view % < 30, study where (shorter cold open, faster first turn, fewer
   scenic shots early) and tighten the RULES in `write_episode.py`; if Shorts' views stay tiny while long videos grow,
   fine — Shorts are discovery.
5b. **Comments.** Reply to every genuine viewer comment listed in `reports/latest.md` (ops.json `reply_to`).
6. **Topics.** Note the top 3 videos' themes in `tools/longform/LEARNINGS.md` (append, dated) so the writer uses them.
6b. **Experiments.** Advance the experiments roadmap one step when its precondition is met; record results.
7. **Commit** on a `claude/...` branch, open a PR into main, merge it. Keep changes small and explained.
8. **Tell the owner** in 3–5 short lines: subscribers / views now vs last review, what changed and why.

## Picture review gate (before every upload; owner, 21 Dec 2026)
No episode is built until every picture passed this check. Paint with `paint-episode.yml`, then open each
`sheets/<ep>/sXX.jpg` on branch voice-test-results at full size next to its narration line, and fail it for:
- extra, missing, merged or jumbled hands, arms or legs (count them for every person);
- marks, spots or blotches on skin; faces swapped or ages mixed (one named reference per picture);
- wrong objects: conch must be a white spiral seashell (not a horn or metal), kalsi round brass carried on the
  hip (not dangling), paan leaf green, chun white paste (not lemon), palanquin on two poles (no wheels);
- anything out of period: jeans, modern sinks or taps, plastic, electric lights, hill or mountain views;
- extra people where the narration has a character alone; people in a shot meant to be empty;
- the picture not showing what the line says (named dishes, the right person, the right action);
- text or letters painted in the picture.
Also read the narration for sensitive wording (no bride's age, nothing that reads as child marriage).
Fix the prompt (`"p"`), repaint, and look again; after two failed repaints change the composition (a wider or
emptier shot, fewer hands) or reuse an approved picture. Then run `python tools/longform/mark_reviewed.py NAME ID ...`
and, after laying the whole set side by side, `mark_reviewed.py NAME --set faces clothes vehicles place food hands strangers text feeling`
(the upload check refuses any picture not marked), add the name to `tools/longform/approved.txt`,
build with `longform-daily.yml` (episode=NAME), and check one frame every ~5 s of the private video before
telling the owner it is ready.

## Never
- Buy views/subscribers, sub-for-sub, view bots, multiple accounts to farm quotas, or any platform-rule evasion.
- Titles or thumbnails that the story does not pay off; gore; a crescent moon in pictures.
- Burned-in subtitles on long videos; promise a fixed daily time in branding.
- Put secrets in the repo or in prompts. Secrets live in GitHub Actions only.
- Rewrite published.json history or delete videos.

## Limits worth knowing
- Pictures: Cloudflare free ≈ 58/day → one episode a day. Pollinations balance is empty.
- YouTube API quota 10,000 units/day: an upload costs 1,600; 3 Shorts + 1 long + captions + thumbnails ≈ 7,500.
  Do not add more daily uploads without removing some.
- The YouTube API cannot read thumbnail CTR or impressions, set end screens, pin comments or start Test & Compare.
- Instagram is not connected yet (owner will do it later).

## Moving light at the picture review (owner, 23 Dec 2026)
While checking each picture at full size, mark every night window that should let in moonlight on its shot:
`"light": {"window": [left, top, width, height]}` as fractions of the picture (this does not repaint it).
Unmarked indoor night shots whose description mentions a window or moonlight fall back to automatic detection.
A carried lantern's light swings and a dusk picture darkens on their own, from the picture's description.
