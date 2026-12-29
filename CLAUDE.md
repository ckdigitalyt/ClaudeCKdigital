# Working rules for Claude in this repository

## Model use (owner's rule, 19 Dec 2026: keep Pro usage low without lowering quality)
- **Newest rule (owner, 25 Dec 2026): Opus 5.6 at medium effort for all tasks**, helper agents included
  (`model: "opus"`, `effort: "medium"`). Where a line below names another model, this line wins.
- **Exception, story scripts (owner, 27 Dec 2026): always Opus 5.6 at extra effort** (`model: "opus"`, `effort: "xhigh"`) for writing,
  rewriting and reviewing episode scripts, narration and titles, reviewer subagents included. Everything else stays at medium.
- **Sonnet 5.5** (`claude-sonnet-5-5`) by default: routine coding and fixes, tests, docs, small changes, daily checks,
  picture reviews, reports, comment replies, ops.json updates.
- **Opus 5.5** (`claude-opus-5-5`) only where deeper reasoning changes the result: architecture, hard debugging
  (after a Sonnet attempt fails or the cause is unclear), security reviews, performance work, major refactors,
  difficult decisions, and planning a change across several files.
- **Story scripts are Opus-only** (owner, 19 Dec 2026: a good script matters most). Writing, rewriting, editing
  and reviewing episode narration, scenes and titles always run on Opus 5.5, including reviewer subagents
  (`model: "opus"`). A Sonnet session that finds a script needs work notes it in LEARNINGS.md or fires the weekly
  writer task (`trig_01EvGjLq2SmSncJVbXjDuHdD`) and does not edit the script itself. Picture prompts (`"p"`),
  comment replies and packaging swaps between already-written title variants are not script writing.
- Big changes: plan with Opus, implement and test with Sonnet (a subagent with `model: "sonnet"` when the work is
  large enough to be worth a cold start), go back to Opus on repeated failure or an architectural problem.
- A session cannot switch its own model. Say which model fits before substantial work; if it is not the one
  running, tell the owner to pick it with `/model`. Never claim a switch that did not happen.
- Never trade correctness, security, reliability or testing for tokens: run `python -m pytest -q` and check the
  output of every change. Do not reopen an approved plan without new evidence; read only the files a task needs.

## Channel rules
- **Autonomy (owner, 29 Dec 2026): do everything without asking; wait for the owner only to review a finished private video and confirm its release.**
  Follow `tools/longform/AUTOPILOT.md` (runs, limits, self-improvement loop).
**Read `tools/longform/RULES.md` first**: the owner's standing rules on one page (every session and every reviewer subagent).
The channel's playbook, standing decisions and history are in `tools/longform/PLAYBOOK.md` and
`tools/longform/LEARNINGS.md`; read the parts a task touches before changing the pipeline.
- Never force-push or re-create the branch `voice-test-results`: it holds the Cloudflare spend counter
  (`cf_usage.json`). Workflows write only their own folder on it.
- Cloudflare spend is capped at $10/month in code (`tools/longform/images_cf.py`); more needs the owner's approval.
- Topic choice (owner, 26 Dec 2026): one subject, evidence from several small channels, an opening that matches the title. See "What we publish
  and why" in RULES.md; `tools/longform/topic_gate.py` blocks voicing without it.
