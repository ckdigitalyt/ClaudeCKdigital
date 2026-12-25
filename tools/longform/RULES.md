# Channel rules (read first, every session and every reviewer)

The owner's standing rules for গল্পজানলা · Golpo Janla, in one place. Each one was set by the owner; the date
says when. If a task seems to need breaking one, ask the owner first. Detail lives in PLAYBOOK.md and LEARNINGS.md;
this page wins if they disagree.

## Publishing
- Nothing goes public without the owner's confirmation; builds upload PRIVATE (22 Dec).
- When a video is made public, post it to Facebook too (blocked: on 24 Dec Facebook answered code 200 "Cannot call API for app on behalf of user", so check the app and
  the person's role in it before making a new token; test with release.yml action=facebook_check. The code posts only
  Shorts, which are off: a teaser for Facebook needs the owner's choice).
- Rebuilding an episode deletes its replaced private copy; public videos are never deleted or re-uploaded.
- Don't change published videos unless the owner asks (24 Dec: not even to re-voice them).
- Shorts are off for now (22 Dec).
- Optimise for views, by honest means only: no bought views, bots or rule evasion.

## Stories (scripts, titles and narration are written and reviewed on Opus only: CLAUDE.md)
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
- Count arms and hands of every person. Two each, joined to their own shoulders.
- The right number of people; the right age; the same face and clothes for a character across shots.
- One style per episode: no photo-realistic picture in a painted episode.
- Nothing out of period: no taps, sinks, pipes, door knobs, glass windows, shirts on 1890s villagers, plastic.
- No crescent moon; no hills or mountains in Bengal scenes; no text in pictures.
- **No eye blinks** (owner, 25 Dec: they look wrong). **No picture held longer than about 7 seconds**: a longer scene gets a
  second, different picture, not a closer crop of the same one. Count fingers AND toes in every picture, zoomed in; a vehicle
  that carries people shows them; widows wear no bangles (check wrists).
- No animated mouths; no AI video except the free Wan2.2 trial on shots with no people (owner, 24 Dec).
- After the review run `python tools/longform/mark_reviewed.py EPISODE`: the upload check blocks any picture
  that was repainted or never reviewed.

## Money
- Cloudflare: at most $10 a month (owner, 25 Dec; was $7), enforced in code (`images_cf.py`). More needs the owner's approval.
- ElevenLabs: Creator plan, 121k credits a month (~6k per episode). Pay-as-you-go top-ups only with the owner's OK.
- Never force-push or re-create the branch `voice-test-results` (it holds the Cloudflare spend counter).

## Before every upload (automatic: `tools/longform/preflight.py`)
ElevenLabs voice, every picture reviewed, end card and title card, 1920x1080 with sound, long enough. A failed
check uploads nothing; fix the cause, never the check.
- **The owner approves each next video.** Automatic jobs paint, voice and build only names in `tools/longform/owner_ok.txt`;
  add one only when the owner says so. `greenlit.txt` is our own script review, not the owner's yes.
