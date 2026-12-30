"""Images for a long-form video with consistent characters: Cloudflare Workers AI FLUX.2 [klein] 4B.

    python tools/longform/images_cf.py SPEC.json OUTDIR [--only id,id,...] [--force]

1. Each character in spec["characters"] gets a reference portrait (OUTDIR/chars/<NAME>.png), made once.
2. Every shot is generated with the portraits of the characters in it as reference images (up to 4), so
   faces and costumes stay the same across the video; the channel style string goes into every prompt.
Free tier: 10,000 neurons/day. One 1536x1024 shot with references costs about 160-180 neurons.
Needs CF_ACCOUNT_ID and CF_API_TOKEN (a token with the Workers AI permission).

Props: spec["props"] = {"TOPOR": {"img": "tools/longform/props/topor.jpg", "desc": "..."}}; a shot or a
character with "props": ["TOPOR"] also gets that object picture as a reference, so costume details that
text alone gets wrong (the groom's topor, the bride's shola mukut) come out right.
When Cloudflare's daily allowance runs out, the remaining images go to Pollinations' FLUX.2 [klein] 4B when
POLLINATIONS_API_KEY is set (same model, references supported, full size; free-tier pollen), then to the official FLUX.2 [klein] 4B
Hugging Face Space on ZeroGPU when HF_TOKEN is set: same model, reference images supported, max 1024 px wide
(upscaled), about 8 images a day on a free account. Shots with no people and no props can then fall back to
NVIDIA's FLUX.2 klein endpoint when NVIDIA_API_KEY is set (text only, ~1 MP; NVIDIA's free tier is for
development and testing, so leave the key unset for production runs).
"""
from __future__ import annotations

import base64
import io
import json
import os
import sys
import time
from pathlib import Path

import requests
from PIL import Image

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"
ROOT = Path(__file__).resolve().parents[2]
NV_URL = "https://ai.api.nvidia.com/v1/genai/black-forest-labs/flux.2-klein-4b"


def run_nvidia(prompt: str, w: int, h: int) -> Image.Image:
    """Text-to-image on NVIDIA (prompt max 800 chars, ~1 MP); upscaled to w x h."""
    key = os.environ["NVIDIA_API_KEY"]
    if prompt.startswith("Scene: ") and ". Style: " in prompt:  # NVIDIA weighs the start: put the style first
        scene, style = prompt[7:].rsplit(". Style: ", 1)
        prompt = f"{style}. {scene}"
    s = (1_040_000 / (w * h)) ** 0.5
    nw, nh = int(w * s) // 16 * 16, int(h * s) // 16 * 16
    last = None
    for attempt in range(6):
        try:
            r = requests.post(NV_URL, headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
                              json={"prompt": prompt[:800], "width": nw, "height": nh}, timeout=150)
            if r.ok:
                im = Image.open(io.BytesIO(base64.b64decode(r.json()["artifacts"][0]["base64"]))).convert("RGB")
                return im.resize((w, h), Image.LANCZOS)
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            if r.status_code in (401, 403, 422):
                break
        except Exception as e:  # noqa: BLE001
            last = str(e)
        print("  nvidia retry:", last, flush=True)
        time.sleep(6 + 6 * attempt)
    raise RuntimeError(last)


THUMB_STYLE = (". Cinematic 2D animated film still, extreme close-up, bright and clear even in a night scene, strong "
               "rim light on the face, saturated colour, high contrast, sharp detail on the face and eyes")
HF_SPACE = "black-forest-labs/FLUX.2-klein-4B"
DEAD: set[str] = set()  # providers whose daily allowance ran out during this run


def run_hf(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    """The official Klein 4B Space on free ZeroGPU (max 1024 a side); upscaled to w x h."""
    from gradio_client import Client, handle_file
    s = min(1024 / w, 1024 / h)
    nw, nh = int(w * s) // 32 * 32, int(h * s) // 32 * 32
    client = Client(HF_SPACE, token=os.environ["HF_TOKEN"], verbose=False)
    gallery = [{"image": handle_file(str(r)), "caption": None} for r in refs[:4]] or None
    last = None
    for attempt in range(3):
        try:
            res, _seed = client.predict(prompt=prompt, input_images=gallery, mode_choice="Distilled (4 steps)", seed=7,
                                        randomize_seed=False, width=nw, height=nh, num_inference_steps=4,
                                        guidance_scale=1.0, prompt_upsampling=False, api_name="/infer")
            path = res.get("path") if isinstance(res, dict) else res
            return Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS)
        except Exception as e:  # noqa: BLE001
            last = str(e)
            if "quota" in last.lower() or "limit" in last.lower():
                DEAD.add("hf")
                break
        print("  hf retry:", last[:200], flush=True)
        time.sleep(15 * (attempt + 1))
    raise RuntimeError(last)


def run_poll(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    """Pollinations' FLUX.2 klein 4B (OpenAI-style edits endpoint when there are references)."""
    key = os.environ["POLLINATIONS_API_KEY"]
    hdr = {"Authorization": f"Bearer {key}"}
    last = None
    for attempt in range(4):
        try:
            if refs:
                files = []
                for r in refs[:4]:
                    im = Image.open(r).convert("RGB")
                    im.thumbnail((768, 768))
                    buf = io.BytesIO()
                    im.save(buf, "PNG")
                    files.append(("image[]", (Path(r).stem + ".png", buf.getvalue(), "image/png")))
                files += [("model", (None, "klein")), ("prompt", (None, prompt)), ("size", (None, f"{w}x{h}"))]
                r = requests.post("https://gen.pollinations.ai/v1/images/edits", headers=hdr, files=files, timeout=240)
            else:
                r = requests.post("https://gen.pollinations.ai/v1/images/generations", headers=hdr, timeout=240,
                                  json={"model": "klein", "prompt": prompt, "size": f"{w}x{h}"})
            if r.ok:
                x = r.json()["data"][0]
                raw = base64.b64decode(x["b64_json"]) if x.get("b64_json") else requests.get(x["url"], timeout=120).content
                return Image.open(io.BytesIO(raw)).convert("RGB").resize((w, h), Image.LANCZOS)
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            if r.status_code in (401, 402, 403):
                DEAD.add("poll")
                break
        except Exception as e:  # noqa: BLE001
            last = str(e)
        print("  pollinations retry:", last, flush=True)
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(last)


def run(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    """Cloudflare first; once its allowance is gone, Pollinations, then the HF Space; then NVIDIA for shots without references."""
    errs = []
    if os.environ.get("IMAGES_PROVIDER") == "pollinations":
        DEAD.add("cf")
    if "cf" not in DEAD:
        try:
            return run_cf(prompt, refs, w, h)
        except Exception as e:  # noqa: BLE001
            errs.append(f"cloudflare: {e}")
    if os.environ.get("POLLINATIONS_API_KEY") and "poll" not in DEAD:
        print("  trying Pollinations", flush=True)
        try:
            return run_poll(prompt, refs, w, h)
        except Exception as e:  # noqa: BLE001
            errs.append(f"pollinations: {e}")
    if os.environ.get("HF_TOKEN") and "hf" not in DEAD:
        print("  trying the Hugging Face Space", flush=True)
        try:
            return run_hf(prompt, refs, w, h)
        except Exception as e:  # noqa: BLE001
            errs.append(f"hf: {e}")
    if not refs and os.environ.get("NVIDIA_API_KEY"):
        print("  trying NVIDIA", flush=True)
        return run_nvidia(prompt, w, h)
    raise RuntimeError(" | ".join(errs) or "no provider left")


# ---------------------------------------------------------------- spend guard (owner, 19 Dec 2026)
# Owner's limit (raised from $7 on 25 Dec 2026): at most $10 a month in all = the $5 Workers Paid plan + at most $5 of usage. Usage is free up to
# 10,000 neurons a UTC day, then $0.011 per 1,000. Every image is counted per UTC day in cf_usage.json on branch
# voice-test-results (shared by all runs); the overage of the billing period (from the 19th) may not pass
# CF_PERIOD_OVERAGE (kept under $5 for estimation error), nor CF_DAY_OVERAGE in one day (so it lasts the month).
FREE_PER_DAY = 10000
CF_PERIOD_OVERAGE = 432000  # neurons ~ $4.75
CF_DAY_OVERAGE = 28000      # neurons ~ $0.30 a day at most (owner, 20 Dec 2026: fixes and the 9B pilot, inside the month's limit)
BILLING_DAY = 19
# Extra neurons the owner approved for one date only.
# 24 Dec 2026, "Some more pictures is fine today", then "Do now" (inked runner thumbnails): ~6 cents.
# 25 Dec 2026, "It's OK to spend some money on the images if more than daily limit...but 2 videos need to be ready"
# (soap and winter picnic): ~22 cents, and it may also pass this month's safety margin; the month still ends under $7.
# Later the same day, "Go ahead with new images...little more money spend on images is fine" (new soap and picnic
# thumbnails): 1,800 more, ~2 cents: all that is left under $7 this month.
# 25 Dec, told that the $7 was used up: "Go ahead with new images now. It's ok": 5,200 more, ~6 cents. The month
# passed $7 by ~3 cents; later that day the owner raised the standing limit to $10.
# 25 Dec, evening: "Any new image required for the picnic and kitchen videos go ahead today now. Few cents is fine":
# 31,000 more in all, ~34 cents, inside the $10 month (second pictures for both videos).
# 25 Dec, night: "For ice thumbnail...paint now", then "Just replicate the successful videos thumbnail with minor
# variation": 4,000 more, ~4 cents, inside the $10 month.
OWNER_EXTRA = {"2026-12-24": 5500, "2026-12-25": 62000}
OWNER_EXTRA_PERIOD: set[str] = set()  # dates whose extra may also pass the monthly margin; none since the $10 limit
# Floors for days whose counter was lost: 2026-12-19 was 21,913 when an old test workflow wiped the branch
# (the counter file is now never wiped; a day's count is the larger of this and the file).
SEED = {"2026-12-19": 21913}
_USAGE_URL = "https://api.github.com/repos/{repo}/contents/cf_usage.json?ref=voice-test-results"


REF_PX = 512  # longest side of a reference; a picture being edited ("edit_of") is sent larger


def _neurons(w: int, h: int, refs: int) -> int:
    """Conservative estimate: ~180 neurons for a 1536x1024 shot with references (measured 160-180).
    klein 9B (pilot only) is billed per megapixel: 1363.64 for the first, 181.82 for each further output or input MP."""
    if MODEL.endswith("-9b"):
        mp = w * h / 1048576
        return int(1400 + 190 * max(0.0, mp - 1) + 50 * refs)
    return int(max(60, 190 * (w * h) / (1536 * 1024)) + (10 if REF_PX <= 512 else 40) * refs)


def _period_start(d):
    import datetime as _dt
    if d.day >= BILLING_DAY:
        return d.replace(day=BILLING_DAY)
    m = d.replace(day=1) - _dt.timedelta(days=1)
    return m.replace(day=min(BILLING_DAY, 28 if m.month == 2 else 30))


def allowed(days: dict, today, cost: int) -> bool:
    """May one more image of `cost` neurons run today without passing the owner's limit?"""
    start = _period_start(today).isoformat()
    over = sum(max(0, n - FREE_PER_DAY) for d, n in days.items() if start <= d < today.isoformat())
    t = int(days.get(today.isoformat(), 0)) + cost
    t_over = max(0, t - FREE_PER_DAY)
    # a one-off extra the owner approves (24 Dec 2026: "if little extra money is required, so be it"), never more than
    # 10,000 (~$0.11) a day and always inside the month's limit below
    extra = min(max(int(os.environ.get("CF_DAY_EXTRA", "0") or 0), 0), 10000)
    dated = OWNER_EXTRA.get(today.isoformat(), 0)
    more = dated if today.isoformat() in OWNER_EXTRA_PERIOD else 0
    return t_over == 0 or (t_over <= CF_DAY_OVERAGE + extra + dated and over + t_over <= CF_PERIOD_OVERAGE + more)


def _usage(add: int = 0):
    """The per-day counter as a dict (after adding `add` to today), or None if it cannot be read/written."""
    import datetime as _dt
    if os.environ.get("GITHUB_ACTIONS") != "true":  # the counter can only be written from a workflow
        return None
    tok, repo = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY", "ckdigitalyt/ClaudeCKdigital")
    if not tok:
        return None
    hdr = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
    url = _USAGE_URL.format(repo=repo)
    today = _dt.datetime.now(_dt.timezone.utc).date()
    for _ in range(4):
        r = requests.get(url, headers=hdr, timeout=30)
        sha, data = None, {}
        if r.ok:
            sha = r.json()["sha"]
            data = json.loads(base64.b64decode(r.json()["content"]).decode() or "{}")
        elif r.status_code != 404:
            return None
        days = dict(data.get("days", {}))
        for d, v in SEED.items():
            days[d] = max(int(days.get(d, 0)), v)
        if not add:
            return days
        days[today.isoformat()] = int(days.get(today.isoformat(), 0)) + add
        keep = (_period_start(today) - _dt.timedelta(days=40)).isoformat()
        days = {d: n for d, n in days.items() if d >= keep}
        body = {"message": f"cf usage {today}: {days[today.isoformat()]}", "branch": "voice-test-results",
                "content": base64.b64encode(json.dumps({"days": days}, indent=1).encode()).decode(),
                **({"sha": sha} if sha else {})}
        if requests.put(url.split("?")[0], headers=hdr, json=body, timeout=30).ok:
            return days
        time.sleep(2)  # another run wrote at the same time: read again
    return None

def run_cf(prompt: str, refs: list[Path], w: int, h: int) -> Image.Image:
    acc, tok = os.environ["CF_ACCOUNT_ID"], os.environ["CF_API_TOKEN"]
    cost = _neurons(w, h, len(refs))
    import datetime as _dt
    days = _usage()
    if days is None or not allowed(days, _dt.datetime.now(_dt.timezone.utc).date(), cost):
        DEAD.add("cf")
        raise RuntimeError("Cloudflare skipped: owner's $10/month limit reached for now" if days is not None
                           else "Cloudflare skipped: usage counter unavailable")
    files = {}
    for i, r in enumerate(refs[:4]):
        im = Image.open(r).convert("RGB")
        im.thumbnail((REF_PX, REF_PX))
        buf = io.BytesIO()
        im.save(buf, "PNG")
        files[f"input_image_{i}"] = (f"ref{i}.png", buf.getvalue(), "image/png")
    files.update({"prompt": (None, prompt), "width": (None, str(w)), "height": (None, str(h))})  # always multipart
    last = None
    for attempt in range(4):
        try:
            r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}",
                              headers={"Authorization": f"Bearer {tok}"}, files=files,
                              timeout=180)
            if r.status_code == 200:
                img = (r.json().get("result") or {}).get("image")
                if img:
                    if _usage(cost) is None:
                        DEAD.add("cf")  # could not record it: stop rather than spend blind
                    return Image.open(io.BytesIO(base64.b64decode(img))).convert("RGB")
            last = f"HTTP {r.status_code}: {r.text[:300]}"
            if r.status_code == 429 or "4006" in r.text:  # daily neuron allowance used up
                DEAD.add("cf")
                break
            if "neurons" in r.text.lower() and "upgrade" not in r.text.lower():
                DEAD.add("cf")  # anything that smells of billing: stop, never retry into charges
                break
            if r.status_code in (401, 403):
                break
        except Exception as e:  # noqa: BLE001
            last = str(e)
        print("  retry:", last, flush=True)
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(last)


# Bengal village life gets these right in every picture (owner review, 19 Dec 2026: a widow in red bangles,
# a ten-year-old painted as a grown man, three identical old men, heads cut off at the top).
CULTURE = ("Authentic West Bengal (India), not generic India: Bengali faces, clothes and houses of the stated year; "
           "a Hindu widow wears a plain borderless white sari, no bangles, no sindoor and no jewellery except tulsi beads; a married "
           "woman wears sindoor in her hair parting and white shankha with red pola bangles; village men wear a dhoti "
           "with a fatua, panjabi or bare chest and a chador or gamchha; nothing newer than the stated year (in old "
           "stories bare wrists, hand-woven unstitched cloth, clay, brass and wood, oil lamps) unless the scene names them; "
           "Bengal is one flat plain to a level horizon with low trees; village houses are mud, "
           "thatch, tin or old brick, never Western; Bengal never has snow, even in winter")
HEADROOM = ("Frame everyone with their whole head and hair inside the picture and clear space above the heads; "
            "nobody cut off at the top edge")
SINGLE = ("One single continuous scene filling the whole frame: no inset pictures, no panels, no collage, no "
          "picture-in-picture, no framed photos of other scenes, no comic strip")
PEOPLE = ("man", "men", "woman", "women", "boy", "girl", "people", "villager", "crowd", "person", "child",
          "children", "figure", "face", "widow", "priest", "family", "couple", "porter", "boatman")


def core(desc: str) -> str:
    """A character's identity without the outfit: 'Bulu, her brother, a skinny ten-year-old boy with ...'."""
    return desc.split(", wearing")[0].split(" wearing ")[0]


# a third arm, a hand growing from a shoulder and a misshapen head got past review in boba_dhora (owner, 23 Dec 2026)
ANATOMY = ("Anatomy: every person has exactly two arms and two hands, each arm joined to that person's own shoulder, "
           "five fingers on each hand, a normal round head; no extra or floating hands")


# Found at review in pithe_bhoot and zamindar_heshel (23-24 Dec 2026): taps and glass panes in 1890s kitchens, shirts on
# villagers, the moon or hills seen through windows (the shared style says "dramatic moonlight"), a cook painted twice.
PERIOD = ("Nothing out of period for the stated year: no taps, sinks, pipes, door knobs, glass window panes (windows are "
          "open wooden shutters or bars), no shirts or buttons on villagers, no plastic")
# hills are not named here: a "no hills" rule put them into three windows of borofer_jahaj (24 Dec 2026)
NO_MOON = "No moon and no crescent moon in the sky; the land is level and flat to the horizon"
ONCE = ("Each person appears exactly once: no duplicated, twin or mirrored figures, no extra bystanders")


# Said to a picture of things only: the rules about faces, saris and hands made the model paint people into close-ups of
# ice (borofer_jahaj s73, 24 Dec 2026: "no people" itself counted as a mention of people).
PLACE = ("Authentic Bengal (India) objects, buildings and landscape of the stated year, nothing newer; flat land, no snow")
EMPTY = "Only the things described: there is nobody in the picture, no person, no face, no hand, no statue"
THUMB_THINGS = (". Extreme close-up, bright and clear even in a night scene, strong rim light, saturated colour, high "
                "contrast, sharp appetising detail")

# a documentary's thumbnail is painted like its film, not as a cartoon still (borofer_jahaj t1, 24 Dec 2026)
THUMB_DOC = (". Realistic oil painting, natural body proportions, bright and clear, strong rim light on the face, saturated "
             "colour, high contrast, sharp detail on the face and eyes")


# Wording that made the painter draw the wrong number of figures or animals: this week's first-train repaints (Dec 2026)
# replaced "passengers", "children", "three carriages in a row" and "one cook with a boat" by exact counts and positions.
_VAGUE_GROUP = ("passengers", "villagers", "children", "bystanders", "onlookers", "a crowd", "a few", "several", "some people",
                "many people", "boatmen")
_BIG_COUNT = ("three", "four", "five", "six", "seven", "eight", "nine", "ten")


def prompt_risks(text: str) -> list:
    """Warnings for a picture prompt whose wording often gives extra, missing or duplicated figures. Advice only: nothing is blocked."""
    import re
    t = text.lower()
    out = []
    for w in _VAGUE_GROUP:
        if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", t) and not re.search(rf"\b(one|two|{'|'.join(_BIG_COUNT)}|\d+)\s+(\w+\s+){{0,2}}{re.escape(w)}", t):
            out.append(f"'{w}' without a number: say exactly how many")
    if re.search(rf"\b({'|'.join(_BIG_COUNT)})\b[^.;:]*\b(in a row|standing|sitting|walking|passengers|carriages|bullocks|boats)\b", t):
        out.append("three or more figures or vehicles: the painter loses count; paint two, or one wide view with every one placed")
    return out


def shows_people(sh: dict) -> bool:
    import re
    t = re.sub(r"\b(no|without) (other )?(people|person|persons|men|women|children|faces?|figures?|crowd)\b", " ", sh["p"].lower())
    return bool(sh.get("chars")) or any(re.search(rf"\b{w}s?\b", t) for w in PEOPLE + (
        "workman", "labourer", "gentleman", "merchant", "storekeeper", "seller", "bearer", "grandmother", "grandfather",
        "clerk", "maid", "guard", "ghost", "bride", "groom", "king", "emperor", "queen", "cook", "farmer", "fisherman", "sailor", "servant"))


# gramer_raat, 31 Dec 2026, 64 pictures with people counted at full size: wrong limbs or fingers in 10 of 45 (22%) whose prompt
# names a hand or something held, in 1 of 19 (5%) of the others.
HAND_WORDS = r"\b(hands?|palms?|fingers?|holds?|holding|squats?|squatting|cross-legged)\b|\bbare ?f(ee|oo)t\b"
HANDS_MAX = 0.35


def hand_shots(shots: list) -> tuple[list, int]:
    """(ids of people pictures whose prompt puts hands or feet in view, number of people pictures)."""
    import re
    people = [sh for sh in shots if sh.get("p") and not sh.get("reuse") and shows_people(sh)]
    return [sh["id"] for sh in people if re.search(HAND_WORDS, sh["p"], re.I)], len(people)


def too_many_hands(shots: list) -> str | None:
    hands, people = hand_shots(shots)
    if people < 10 or len(hands) <= HANDS_MAX * people:
        return None
    return (f"{len(hands)} of {people} people pictures name hands, feet or something held (limit {HANDS_MAX:.0%}): these come out wrong "
            f"four times as often. Rewrite some with a shawl over the arms, from the chest up, or the thing alone: {', '.join(hands)}")


def _old_year(setting: str) -> bool:
    import re
    return any(int(y) < 1950 for y in re.findall(r"\b(1[0-9]{3})\b", setting or ""))


def lean_prompt(sh: dict, spec: dict) -> str:
    """Only what should be seen, said once. FLUX has no negative prompt: the shared rules above ("no glass panes, no
    snow, no moon, no shirts, no extra hands, except tulsi beads") put just those things into 30 of 43 pictures of
    purono_rannaghar (25 Dec 2026). An episode opts in with "prompt_mode": "lean"."""
    chars, names = spec.get("characters", {}), sh.get("chars", [])
    who = "".join(f"Image {i + 1} is {chars[n]}. Keep this same face, age and clothing. " for i, n in enumerate(names))
    props = spec.get("props", {})
    pnames = [k for k in sh.get("props", []) if k in props][: max(0, 4 - len(names))]
    who += "".join(f"Image {len(names) + i + 1} is {props[k]['desc']}. Keep exactly this same one: same shape, colour and parts. "
                   for i, k in enumerate(pnames))
    style = sh.get("style") or spec["style"]
    if not shows_people(sh):  # "true-to-life Bengali faces" put stray men into 12 empty scenes (picnic, 28 Dec 2026)
        style = ", ".join(c for c in style.split(", ") if "face" not in c.lower())
    place = sh.get("place") or spec.get("paint_setting", spec.get("setting", ""))  # "place": a town shot in a village film
    # a thumbnail with its own "style" (a film photograph, 25 Dec 2026) must not be pushed to harsh contrast
    kind = "Bright, bold, high contrast. " if sh.get("thumb") and not sh.get("style") else ""
    return f"{kind}{style}. {who}{sh['p']}. {place}.".replace("..", ".")


def shot_prompt(sh: dict, spec: dict, out: Path) -> str:
    if sh.get("edit_of"):  # change one thing in a finished picture: its own words only, none of the scene rules
        return sh["p"]
    if (sh.get("prompt_mode") or spec.get("prompt_mode")) == "lean":
        return lean_prompt(sh, spec)
    style, chars, props = sh.get("style") or spec["style"], spec.get("characters", {}), spec.get("props", {})
    names = sh.get("chars", [])
    pnames = [k for k in sh.get("props", []) if k in props][: max(0, 4 - len(names))]
    # an episode that jumps between eras lists them all in "setting"; sent with every picture, that list makes the
    # model paint a collage of every era (paan_itihas, 20 Dec 2026), so such episodes give a one-place "paint_setting"
    setting = spec.get("paint_setting", spec.get("setting"))
    where = f" Setting: {setting}." if setting else ""
    people = bool(names) or shows_people(sh)
    if not people:  # the episode's style line often speaks of faces: drop that clause
        style = ", ".join(c for c in style.split(", ") if "face" not in c.lower())
    # a scene set outside Bengal ("abroad": a frozen Boston lake) must not be told "Bengali faces, never snow"
    culture = "" if sh.get("abroad") else f" {CULTURE if people else PLACE}."
    extra = (f" {HEADROOM}.{culture} {SINGLE}. {ANATOMY}. {ONCE}." if people else f"{culture} {EMPTY}. {SINGLE}.")
    if sh.get("period") or _old_year(setting or ""):  # "period": an old shot in an episode that spans several eras
        extra += f" {PERIOD}."
    if "moon" not in sh["p"].lower():
        extra += f" {NO_MOON}."
    if names or pnames:
        who = " ".join(f"Image {i + 1} shows {core(chars[n])}." for i, n in enumerate(names))
        who += "".join(f" Image {len(names) + i + 1} shows {props[k]['desc']}." for i, k in enumerate(pnames))
        ages = " ".join(f"{n.title()} must look exactly the age given, as in image {i + 1}." for i, n in enumerate(names))
        prompt = (f"{who} Scene: {sh['p']}.{where} Keep each person's face, age, hair and features exactly as in their "
                  f"reference image; clothing as in the reference unless the scene says otherwise. {ages}{extra} "
                  f"Style: {style}")
    else:
        prompt = f"Scene: {sh['p']}.{where}{extra} Style: {style}"
    if sh.get("thumb"):  # a thumbnail with its own "style" (inked comic, 25 Dec 2026) must not be told "oil painting"
        prompt = prompt.replace("Scene: ", "A YouTube thumbnail image. ", 1) + (
            "" if sh.get("style") else THUMB_THINGS if not people else THUMB_DOC if spec.get("format") == "documentary" else THUMB_STYLE)
    # the style also leads: at the end of a ~2,300-character prompt the model sometimes ignored it and painted a
    # photographic or pencil-sketch picture in the middle of a cartoon video (owner review, boba_dhora 1:52, 5:18)
    return f"Art style: {style}; painted, not photographic, not a pencil sketch. " + prompt


def contact_sheet(spec: dict, out: Path) -> None:
    """OUTDIR/_sheet.jpg: every picture of the episode, labelled, for the review before release."""
    from PIL import ImageDraw
    fs = [out / f"{sh['id']}.jpg" for sh in spec["shots"] if (out / f"{sh['id']}.jpg").exists()]
    if not fs:
        return
    c, w, h = 8, 384, 256
    sheet = Image.new("RGB", (c * w, h * ((len(fs) + c - 1) // c)), (16, 16, 16))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs):
        x, y = (i % c) * w, (i // c) * h
        sheet.paste(Image.open(f).convert("RGB").resize((w - 4, h - 4)), (x + 2, y + 2))
        d.rectangle((x + 2, y + 2, x + 52, y + 22), fill=(0, 0, 0))
        d.text((x + 6, y + 5), f.stem, fill=(255, 220, 0))
    sheet.save(out / "_sheet.jpg", quality=85)


def approved(name: str, f: Path) -> bool:
    """This exact file was reviewed at full size (reviewed/<episode>.json holds its sha1). A build never paints over it,
    even when the note beside it holds an older prompt (29 Dec 2026: a build repainted 77 approved picnic pictures)."""
    import hashlib
    r = Path(__file__).resolve().parent / "reviewed" / f"{name}.json"
    return f.exists() and r.exists() and json.loads(r.read_text()).get(f.stem) == hashlib.sha1(f.read_bytes()).hexdigest()


def missing(spec: dict, out: Path, name: str = "") -> list[str]:
    """Pictures still to paint: absent, or painted from an older text of the shot (the same test main() makes)."""
    shots = [sh for sc in spec["scenes"] for sh in sc.get("shots", []) if not sh.get("reuse")] + spec.get("thumb_art", [])
    out_ids = []
    for sh in shots:
        f = out / f"{sh['id']}.jpg"
        side = f.with_suffix(".txt")
        if not f.exists() or (side.exists() and sh["p"] not in side.read_text() and not approved(name, f)):
            out_ids.append(sh["id"])
    return out_ids


def main():
    spec_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    if "--missing" in sys.argv:
        print(json.dumps(missing(json.loads(spec_path.read_text()), out, spec_path.stem)))
        return
    if "--sheet" in sys.argv:
        spec = json.loads(spec_path.read_text())
        spec["shots"] = [sh for sc in spec["scenes"] for sh in sc.get("shots", []) if not sh.get("reuse")]
        contact_sheet(spec, out)
        return
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    force = "--force" in sys.argv
    spec = json.loads(spec_path.read_text())
    style, chars = spec["style"], spec.get("characters", {})
    props = spec.get("props", {})
    if "scenes" in spec:  # episode file: shots live inside the scenes
        spec["shots"] = [sh for sc in spec["scenes"] for sh in sc.get("shots", []) if not sh.get("reuse")]
    # thumbnail paintings (t1..t3): made for the feed, 16:9, more dramatic than the story frames
    # (an entry may say "thumb": false, "size": [1536, 1024]: an extra version of a scene picture to choose from)
    spec["shots"] += [{"size": [1600, 896], "thumb": True, **t} for t in spec.get("thumb_art", [])]
    every = spec["shots"]
    (out / "chars").mkdir(parents=True, exist_ok=True)
    made = 0
    if only is None and not force:  # approved pictures stay; portraits only for the shots that are really painted
        todo = set(missing(spec, out, spec_path.stem)) if "scenes" in spec else {sh["id"] for sh in spec["shots"]}
        # a first painting (not a repair or a rebuild) is stopped before it costs anything
        if "scenes" in spec and len(todo) > 20 and (why := too_many_hands(spec["shots"])):
            sys.exit(f"not painted: {why}")
        spec["shots"] = [sh for sh in spec["shots"] if sh["id"] in todo]
    wanted = {c for sh in spec["shots"] if only is None or sh["id"] in only for c in sh.get("chars", [])}
    if only:
        wanted |= {c for c in chars if c in only}
    for c in list(wanted):  # a portrait built from another needs that one first
        b = spec.get("char_base", {}).get(c)
        if b:
            wanted.add(b["from"] if isinstance(b, dict) and b["from"] in chars else b if isinstance(b, str) else c)
    for name, desc in chars.items():
        if name not in wanted:
            continue
        f = out / "chars" / f"{name}.png"
        if own := spec.get("char_img", {}).get(name):  # a portrait checked and corrected by hand, kept in the repository
            Image.open(ROOT / own).convert("RGB").save(f)
            continue
        # "char_version": {"HARU": 2} repaints a portrait whose description was fixed (paan, 20 Dec 2026)
        ver = str(spec.get("char_version", {}).get(name, ""))
        vf = f.with_suffix(".v")
        stale = bool(ver) and (not vf.exists() or vf.read_text().strip() != ver)
        if f.exists() and not stale and not (force and only and name in only):
            continue
        print("character", name, flush=True)
        base = spec.get("char_base", {}).get(name)  # same person in another outfit: build from that portrait
        if isinstance(base, dict):  # {"from": portrait, "props": [...], "edit": "what to change"}
            refs = [out / "chars" / f"{base['from']}.png"] + [ROOT / props[k]["img"] for k in base.get("props", [])]
            lead = "Image 1 shows the person. " + " ".join(
                f"Image {i + 2} shows {props[k]['desc']}." for i, k in enumerate(base.get("props", []))) + \
                f" {base['edit']} Keep the face, expression and everything else exactly as in image 1. "
        else:
            refs = [out / "chars" / f"{base}.png"] if base else []
            lead = "Image 1 shows the same person; keep her face exactly. " if base else ""
        img = run(f"{lead}Character reference portrait, upper body, facing the viewer, plain light grey background, neutral daylight. "
                  f"{desc}. Style: {style}", refs, 768, 768)
        img.save(f)
        if ver:
            vf.write_text(ver)
        made += 1
    for sh in spec["shots"]:
        f = out / f"{sh['id']}.jpg"
        if only is not None and sh["id"] not in only:
            continue
        prompt = shot_prompt(sh, spec, out)
        side = f.with_suffix(".txt")  # the prompt each picture was made from: an edited prompt repaints the shot
        # repaint only when the shot's own text changed, not when a rule shared by every shot was edited
        if f.exists() and not force and (not side.exists() or sh["p"] in side.read_text()):
            continue
        for w in prompt_risks(sh["p"]):
            print(f"WARNING {sh['id']}: {w}", flush=True)
        names = sh.get("chars", [])
        pnames = [k for k in sh.get("props", []) if k in props][: max(0, 4 - len(names))]
        refs = [out / "chars" / f"{n}.png" for n in names] + [ROOT / props[k]["img"] for k in pnames]
        global REF_PX
        REF_PX = 1024 if sh.get("edit_of") else 512
        if sh.get("edit_of"):
            refs = [ROOT / sh["edit_of"]]
        print("shot", sh["id"], f"({len(refs)} refs)", flush=True)
        try:
            run(prompt, refs, *sh.get("size", [1536, 1024])).save(f, quality=94)
            side.write_text(prompt if sh["p"] in prompt else f"{prompt}\n[{sh['p']}]")
            made += 1
        except Exception as e:  # noqa: BLE001
            print("  FAILED", sh["id"], e, flush=True)
    print(f"done: {made} images generated", flush=True)
    contact_sheet({"shots": every}, out)


if __name__ == "__main__":
    main()
