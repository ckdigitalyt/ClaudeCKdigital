# Channel rules (read first, every session and every reviewer)

The owner's standing rules for গল্পজানলা · Golpo Janla, in one place. Each one was set by the owner; the date
says when. If a task seems to need breaking one, do it another way. Detail lives in PLAYBOOK.md and LEARNINGS.md;
this page wins if they disagree.

## Who decides (owner, 29 Dec 2026)
**Everything runs without asking the owner, except one step: they review the finished PRIVATE video and confirm it before a release time is set.**
How each run works, the spending limits and the self-improvement loop: AUTOPILOT.md. Older lines anywhere that wait for the owner's yes on a
topic, title, sketch, script or Facebook post no longer apply; the money limits below do.

## Publishing
- Nothing goes public without the owner's confirmation of that exact build; builds upload PRIVATE (22 Dec).
- When a video is made public, post it to Facebook too. **Works since 27 Dec 2026 through the vidIQ connector** (the Golpo Janla Page is connected, 0
  credits): `vidiq_social_account_list` for the Page id, `vidiq_social_post_draft_create` (short Bengali text + YouTube link + the comment
  question), `vidiq_social_post_publish` once the video is public, then `vidiq_social_post_status`. First post: kitchen,
  27 Dec. **Always attach the thumbnail** (`vidiq_upload_image` with the i.ytimg.com maxresdefault link, then `media`): a link alone shows no
  picture. With a picture Facebook shows only about two lines before "See more": one short hook line, then the YouTube link on line 2. The `postUrl` it returns does not open in the Facebook app: tell the owner to open the
  Page itself. The Page is public (checked 27 Dec from the owner's own account); posts cannot be deleted from here. Our own route (`release.yml` action=facebook) is still blocked (24 Dec, code 200) and posts only Shorts, which are off.
- Rebuilding an episode deletes its replaced private copy; public videos are never deleted or re-uploaded.
- Published videos: title and thumbnail may change on data (rule 6 below); the video itself is never re-made (24 Dec).
- Shorts are off for now (22 Dec).
- Optimise for views, by honest means only: no bought views, bots or rule evasion.

## What we publish and why (owner agreed, 26 Dec 2026, after a study of 184 new Bengali channels: LEARNINGS.md)
These lines replace every older plan that alternates ghost stories and history (PLAYBOOK, topics.txt, queue.txt, scheduled writer task).
1. **One subject: how Bengalis lived 50-150 years ago** (winter, food, bathing, travel, weddings, a day in a life). No ghost stories for now.
2. **Topics by evidence, not by taste.** At least three small channels (under 50k subscribers) passed 10,000 views on the theme in the last
   45 days, and most tries did not fail; count the flops too. One big hit is not proof: that is how the ice video was chosen. Runner,
   letters and ice are weak themes.
3. **The first picture and first sentence show exactly what the title and thumbnail promise**: same time, same place, same thing. (The feast
   promised 800 years ago and opened in 1955: half the viewers left in the first minute.) Check it again on the built video.
4. **Be early.** Research a theme again right before its script; if its hits are more than about three weeks old and new copies get little, skip it.
   Seasonal videos come out at the start of the season.
5. **Follow a hit fast:** two or three close follow-ups within a week, each with its own hook, never a long run. A first hit does lift the next
   videos: in 14 of 18 channels the five after it did better than the five before (middle value 3 times).
6. **Leave title and thumbnail alone** for at least 3 days after release unless something is wrong; judge on data (impressions and click-through).
7. Compare us with ordinary new channels, not only with the winners, and tell the owner plainly when a forecast was wrong.
8. **Plan 3-6 weeks ahead** (owner, 26 Dec: "we were late by few weeks"): season dates from search data, and once a week what is rising in Hindi and on
   small Bengali channels (`tools/research/lead_search.py`). Never reuse a hit's title: same theme, own angle. Draft plan: CALENDAR_2027.md.
9. **Packaging and opening** (owner, 26 Dec, after checking MrBeast's advice against our data):
   a. Title and thumbnail pass the evidence review (checklist: `PACKAGING.md`; enforced by `topic_gate.py`) on Opus 5.6 at extra effort before any script is written (owner, 29 Dec: "much more
      review, research and analysis"): real hits and flops side by side, at least 10 titles and 4 thumbnail ideas, best pair chosen.
   b. One-second test: a thumbnail that cannot be understood in one second is dropped.
   c. Old-photo tone on every history thumbnail (owner, 26-27 Dec): muted, realistic colours, neutral grey-blue sky, never yellow, sunny-modern or
      black-and-white; people and the main object stay clear, lettering stays bright (`thumb_tools/oldphoto.py`, `oldphoto_dark.py`).
   d. The first 5 seconds show exactly what the title promises (tightens rule 3).
   e. About 2 days after release, when the data is in, read where viewers leave and note it in LEARNINGS.md. The feast lost 35% by 0:29.
   f0. **The old time is felt at once** (owner, 31 Dec, soap video: "that sense of old historical time is not coming through"): "N বছর আগে" or the year
      stands in the title or on the thumbnail, and the picture itself shows the period (house, dress, brass, lamp). Shortening a title never drops the time.
      **Pattern the owner approved (picnic, 31 Dec):** a short memory line ("মনে পড়ে সেই শীত?"), a red strip with place + year ("পাড়ার চড়ুইভাতি, ১৯৭৪"), one whole period scene with people in faded photo colours (street, village, vehicle; not a close-up at a wall); the title then asks a concrete question. Title form the owner worded (soap, 31 Dec): "১৫০ বছর আগে … কী দিয়ে?": the time first, then one plain everyday question; not a family riddle ("ঠাকুমার ঠাকুমা"). When the title already carries the time and the question, the thumbnail shows the act itself, large and at a glance (soap: the owner chose the man rubbing clay into his hair over the wide old lane). Before writing a title, list the most watched videos on the same topic and follow the form of the closest one, in our own words and only with things that are in the film (picnic, owner 31 Dec: "occasion: three remembered things", from a 529k film; not a riddle).
   f. The thumbnail's words add something new and never repeat the title (owner, 28 Dec). Winter: the title says no quilt, the picture says
      "৩ জনের একটাই কাঁথা!". Both stay on the same subject.
   g. Five competing openings (first 2-3 sentences) are written for every script before voicing; the reviewer picks the strongest and the
      review notes list all five and why (owner, 28 Dec).
   h. A small new question about every 1-2 minutes, always really answered; the ONE promised answer still waits for the last quarter
      (owner, 28 Dec). No empty teasers, no "this will change your life", no shock predictions.
   Titles: 32-45 characters, never over 50 (owner, 31 Dec 2026), strongest words first. Our data shows no gain in views from length alone.
`topic_gate.py` enforces 1-3 before any ElevenLabs credit is spent on a new episode.

## Stories (scripts, titles and narration are written and reviewed on Opus 5.6 at extra effort (xhigh) only: CLAUDE.md)
- **One clear topic per video** (24 Dec): title, thumbnail and script must be about the same thing. A food-history
  video has no zamindar in front; a zamindar video is about zamindars.
- Proven themes only, varied, never copied. Episodes are 8–9 min; the cartoon format is a ~4-min exception.
- Never state a bride's age; nothing that reads as child marriage.
- A ghost never touches or sits on a child.
- A grandmother is about 65 (ELDER_WOMAN voice).
- No "every day 7 PM" or any fixed daily time in branding or descriptions.
- The end card says "নতুন গল্প".

## Voice and sound
- **ElevenLabs only** (24 Dec). No local voice ever ships; out of credits = the build stops. West Bengal voices.
- No ElevenLabs credits on an episode until its topic and script pass the deep review (24 Dec): the review goes in
  `tools/longform/reviews/NAME.md` and the name in `tools/longform/greenlit.txt`; the build refuses to voice anything else.
- **Once an episode is voiced, its script is final** (24 Dec: ElevenLabs is too costly to pay again and again). Fix
  pictures, title, thumbnail or motion only. The build stops if a voiced script changed (`voice_locked.json`);
  re-voicing needs the owner's OK each time.
- No burned-in subtitles on long videos.

## Pictures (look at every one at full size before approving: PLAYBOOK "Picture review gate")
- Image quality is key; never compromise on it.
- **Look at every shot as the film crops it, not only at the painting; the build now refuses without it (`mark_reviewed.py NAME --framing`, 1 Jan)** (31 Dec: the quinine tube was cut off and a bare wall stayed): the named thing
  must be inside the frame of the built video.
- Count arms and hands of every person. Two each, joined to their own shoulders.
- **Backgrounds get their own look** (2 Jan 2027: an electric pole with wires in a street of 1850 had passed). Run `background_sheets.py EPISODE DIR OUT`
  and check every sheet for poles, wires, aerials, hills, tyre treads and modern clothes on far people BEFORE `mark_reviewed.py`.
- **Follow every long thing from end to end** (2 Jan 2027: a palanquin pole that ran through a bearer's face had passed two reviews). Poles, oars, ropes,
  sticks and reins: both ends must be joined to something and none may cross a face or a body. The picture model cannot paint a carried palanquin:
  show palanquins standing on their feet, seen straight from the side, with the bearers sitting beside them.
- **Counting is written down and enforced** (owner, 31 Dec 2026: a six-toed foot reached them). Make the views with `zoom_sheets.py`
  (one picture with people per view, then a `--crops` sheet of every hand and foot) and mark with the counts:
  `mark_reviewed.py EP s10=h5,h4,f3/h5`. No count, no build. Four pictures per sheet is only for the side-by-side set review.
- In the same zoom look for: jewellery on a widow (neck, ears, wrists, rings), people eating rice with forks or spoons (right hand only),
  tools floating with no hand on them, painter's signatures, and smooth blurred patches where a signature was wiped (corners).
- Prompts avoid the risk: hands behind the back, under a shawl or outside the frame unless the story needs them; feet out of frame.
- The right number of people; the right age; the same face and clothes for a character across shots.
- One style per episode: no photo-realistic picture in a painted episode.
- Nothing out of period: no taps, sinks, pipes, door knobs, glass windows, shirts on 1890s villagers, plastic.
- No crescent moon; no hills or mountains in Bengal scenes; no text in pictures.
- **No eye blinks** (owner, 25 Dec: they look wrong). **No picture held longer than about 7 seconds**: a longer scene gets a
  second, different picture, not a closer crop of the same one. Count fingers AND toes in every picture, zoomed in; a vehicle
  that carries people shows them; widows wear no bangles (check wrists).
- No animated mouths; no AI video except the free Wan2.2 trial on shots with no people (owner, 24 Dec).
- **Poor pictures never reach a public video** (owner, 28 Dec 2026: "not acceptable"; the picnic video was taken down and repainted).
  Two reviews, both enforced in code: (1) each picture alone at full size, hands and feet zoomed, marked by name; (2) the whole
  video's pictures side by side against the nine `SET_CHECKS` in `preflight.py` (faces, clothes, vehicles, place, food, hands,
  strangers, text, feeling), then `mark_reviewed.py EPISODE --set ...`. A repaint undoes (2). No build and no release without both.
  "Good enough" is a fail: repaint it. If in doubt, imagine the owner pausing on it.
- A vehicle or object seen in several pictures gets one fixed reference (`"props"`), a main character one checked portrait
  (`"char_img"`); look at the portraits before painting any scene.
- After the review run `python tools/longform/mark_reviewed.py EPISODE ID=COUNTS ID ...`: the upload check blocks any picture
  that was repainted or never reviewed.

## Money
- Cloudflare: at most $10 a month (owner, 25 Dec; was $7), enforced in code (`images_cf.py`). More needs the owner's approval.
- ElevenLabs: Creator plan, 121k credits a month (~6k per episode). Pay-as-you-go top-ups only with the owner's OK.
- **Do not ask before small ElevenLabs spends** (owner, 27 Dec: "Why are you asking my permission everytime"): voice tests and fixing a
  few wrong seconds, up to about 500 credits a time; do it and report the cost. Voicing an approved, reviewed script needs no second OK.
  Still ask before re-voicing a whole episode or paying for top-ups.
- ElevenLabs connector (MCP): half the credits until 31 Dec 2026, tested 27 Dec (130 characters = 65 credits, `eleven_v4`, our narrator).
  Always pass `generations_count: 1` (the default 2 charges twice). The API, which our workflows use, gets no discount.
  **Use it for all new voicing while it is half price** (owner, 27 Dec: "makes sense to use from now onwards"): `voice_takes.py list NAME`
  gives each line with its voice and settings, `save` keeps the recording, then run `voice-episode.yml` as usual (it buys only
  what is missing). **Only for a few lines** (30 Dec: each line costs about 5,000 Claude
  tokens to fetch, so a whole film burns ~300,000 to save ~4,000 credits): whole episodes go through the workflow. From 1 Jan check the price with `estimate_only`; if it is no longer cheaper, go back to the workflow alone.
- **Pictures stay on Cloudflare** (owner, 27 Dec: "3 inr per picture is too much"): about 190 neurons = $0.002 each. ElevenLabs pictures
  (`gpt-image-2.5-sunburst`) cost 95 credits (~INR 1.5) at half price, 190 (~INR 3) after: do not use them without the owner's OK.
- Never force-push or re-create the branch `voice-test-results` (it holds the Cloudflare spend counter).

## Before every upload (automatic: `tools/longform/preflight.py`)
ElevenLabs voice, every picture reviewed, end card and title card, 1920x1080 with sound, long enough. A failed
check uploads nothing; fix the cause, never the check.
- Automatic jobs paint, voice and build only names in `tools/longform/owner_ok.txt`: add a name once its title, thumbnail and script reviews
  have passed (owner, 29 Dec; before that it needed their yes for each video). `greenlit.txt` is the script review.

- **vidIQ (owner, 2 Jan 2027: "You don't need to ask approval every time before accessing vidiq"):** use it without asking. Free tools are allowed in `.claude/settings.json`; the credit limits stay.
