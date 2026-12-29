"""Forecast beside result for every video, so the process learns from its misses (AUTOPILOT.md, "Learn").

    python tools/longform/scorecard.py            what is due now (missing forecasts, results to fill in)
scorecard.json: {episode: {video, public (date), topic, title, thumb, new_thing,
                           forecast: {impressions, ctr, views7, hold30, why}, day2: {...}, day7: {...}, cause, lesson}}
"""
import datetime as dt
import json
import sys
from pathlib import Path

LF = Path(__file__).resolve().parent
FORECAST = ("impressions", "ctr", "views7", "hold30", "why")


def load() -> dict:
    f = LF / "scorecard.json"
    return json.loads(f.read_text()) if f.exists() else {}


def missing_forecast(name: str, cards: dict) -> list[str]:
    c = cards.get(name) or {}
    fc = c.get("forecast") or {}
    return ([k for k in ("topic", "title", "thumb", "new_thing") if not c.get(k)]
            + [f"forecast.{k}" for k in FORECAST if fc.get(k) in (None, "")])


def due(cards: dict, today: dt.date) -> list[str]:
    out = []
    for n, c in cards.items():
        if not c.get("public"):
            continue
        age = (today - dt.date.fromisoformat(c["public"])).days
        for d in (2, 7):
            # the daily files run about two days late
            if age >= d + 2 and not c.get(f"day{d}"):
                out.append(f"{n}: day-{d} result")
        if c.get("day7") and not (c.get("cause") and c.get("lesson")):
            out.append(f"{n}: cause and lesson")
    return out


def confirmed() -> set[str]:
    f = LF / "confirmed.txt"
    if not f.exists():
        return set()
    return {ln.split("|")[0].strip() for ln in f.read_text().splitlines() if ln.count("|") >= 2 and not ln.startswith("#")}


if __name__ == "__main__":
    print("\n".join(due(load(), dt.date.today())) or "nothing due")
    sys.exit(0)
