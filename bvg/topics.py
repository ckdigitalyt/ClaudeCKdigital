"""Topic selection with publish history so the channel never repeats itself."""
from __future__ import annotations

import datetime as dt
import json
import logging

import yaml

from .config import DATA

log = logging.getLogger("bvg.topics")
HISTORY = DATA / "history.json"
TOPICS = DATA / "topics.yaml"


def load_history() -> list[dict]:
    if HISTORY.exists():
        return json.loads(HISTORY.read_text(encoding="utf-8"))
    return []


def save_history(entries: list[dict]) -> None:
    HISTORY.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def record(topic: str, title: str, video_id: str | None, status: str) -> None:
    entries = load_history()
    entries.append({
        "date": dt.date.today().isoformat(),
        "topic": topic,
        "title": title,
        "video_id": video_id,
        "status": status,
    })
    save_history(entries)


def _new_topics_from_llm(llm, used: list[str], n: int = 15) -> list[str]:
    prompt = (
        "Suggest {n} NEW video topics for a Bengali YouTube channel that tells immersive, "
        "story-driven narratives about everyday life, journeys, crafts, disasters and adventures in "
        "old Bengal (Mughal era to early 20th century, both West Bengal and present-day Bangladesh). "
        "Each topic must be a specific, vivid one-line premise in English with place, era and a hook "
        "(danger, mystery or emotion). Avoid these already-used topics:\n- " + "\n- ".join(used[-80:]) +
        '\nReturn JSON: {{"topics": ["...", "..."]}}'
    ).format(n=n)

    def ok(obj):
        assert isinstance(obj.get("topics"), list) and len(obj["topics"]) >= 3

    return llm.complete(prompt, json_mode=True, validate=ok, temperature=1.0)["topics"]


def pick_topic(llm=None, override: str | None = None) -> str:
    if override:
        return override
    used = {e["topic"] for e in load_history() if e.get("status") in {"uploaded", "rendered"}}
    seeds = yaml.safe_load(TOPICS.read_text(encoding="utf-8")) or []
    for t in seeds:
        if t not in used:
            return t
    if llm is None:
        raise RuntimeError("all seed topics used and no LLM available to invent new ones")
    fresh = [t for t in _new_topics_from_llm(llm, sorted(used)) if t not in used]
    seeds.extend(fresh)
    TOPICS.write_text(yaml.safe_dump(seeds, allow_unicode=True, width=200), encoding="utf-8")
    log.info("added %d new topics from LLM", len(fresh))
    return fresh[0]
