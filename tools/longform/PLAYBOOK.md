# গল্পজানলা — autonomous operating playbook

The owner handed the channel over to be run autonomously ("full control"). Every review session follows this file.
Goal: as many views and subscribers as possible over the coming weeks, by honest means.

## What runs by itself
| When (IST) | What | Where |
|---|---|---|
| 13:11 daily | paint, voice, render, upload the next queued episode (public 19:00), its Short (21:00), 2 extra Shorts (next 2 days 10:00 / 15:30), Facebook Reels of all three | `.github/workflows/longform-daily.yml` → `tools/longform/daily.py` |
| 20:40 daily | apply `tools/longform/ops.json`, write `reports/latest.md` + `reports/DATE.json` | `.github/workflows/channel-report.yml` → `tools/longform/report.py` |
| 21:07 daily | post comments that waited for videos to go public | `longform-comments.yml` |
| Saturday 14:17 | write episodes so 7 are queued | scheduled task "write next week's scripts" |
| every 2 days 22:23 | review (this playbook) | scheduled task "Golpo Janla review" |

## Review checklist (every 2 days)
1. **Health.** `gh api "repos/ckdigitalyt/ClaudeCKdigital/actions/runs?per_page=30"`: any failed run of the
   daily, report or comments workflow? Read its log (`gh api .../actions/runs/ID/jobs`, then the job's logs URL) and fix
   the cause in the repo. Check that `published.json` gained an entry every day and the queue has ≥ 4 waiting.
2. **Read `reports/latest.md`** (and older `reports/*.json` for trends). Note: analytics lag 1–2 days.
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
6. **Topics.** Note the top 3 videos' themes in `tools/longform/LEARNINGS.md` (append, dated) so the writer uses them.
7. **Commit** on a `claude/...` branch, open a PR into main, merge it. Keep changes small and explained.
8. **Tell the owner** in 3–5 short lines: subscribers / views now vs last review, what changed and why.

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
