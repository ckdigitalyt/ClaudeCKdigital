"""Bengali text helpers."""
from __future__ import annotations

import re

BENGALI = re.compile(r"[ঀ-৿]")
LATIN = re.compile(r"[A-Za-z]")
SENTENCE_SPLIT = re.compile(r"(?<=[।!?৷])\s+")
_EN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def bengali_ratio(text: str) -> float:
    bn = len(BENGALI.findall(text))
    lat = len(LATIN.findall(text))
    return bn / max(1, bn + lat)


def words(text: str) -> list[str]:
    return [w for w in re.split(r"\s+", text.strip()) if w]


def word_count(text: str) -> int:
    return len(words(text))


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_SPLIT.split(text.strip()) if s.strip()]


def to_bengali_digits(text: str) -> str:
    return text.translate(_EN_DIGITS)


def clean_narration(text: str) -> str:
    """Remove markup an LLM may leak and normalise punctuation for TTS + subtitles."""
    text = re.sub(r"[*#_`~>|\[\]{}]", "", text)
    text = re.sub(r"\((?:দৃশ্য|scene|Scene)[^)]*\)", "", text)
    text = text.replace("“", "\"").replace("”", "\"").replace("‘", "'").replace("’", "'")
    text = text.replace('"', "")  # quotes add nothing when narrated and clutter subtitles
    text = re.sub(r"\.{2,}|…", "...", text)
    text = re.sub(r"(?<=[ঀ-৿])\.(?=\s|$)", "।", text)  # latin full stop after bn -> dari
    text = re.sub(r"\s+([,।!?])", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = to_bengali_digits(text)
    if text and text[-1] not in "।!?":
        text += "।"
    return text


def chunk_for_subtitles(sentence: str, max_chars: int = 42) -> list[str]:
    """Split a sentence into subtitle-sized pieces, preferring commas, then word boundaries."""
    if len(sentence) <= max_chars:
        return [sentence]
    pieces: list[str] = []
    for part in re.split(r"(?<=[,;:—])\s+", sentence):
        if len(part) <= max_chars:
            pieces.append(part)
            continue
        line = ""
        for w in part.split():
            if line and len(line) + 1 + len(w) > max_chars:
                pieces.append(line)
                line = w
            else:
                line = f"{line} {w}".strip()
        if line:
            pieces.append(line)
    # merge tiny tails into the previous piece
    merged: list[str] = []
    for p in pieces:
        if merged and (len(p) < 10 or len(merged[-1]) + 1 + len(p) <= max_chars):
            merged[-1] = f"{merged[-1]} {p}"
        else:
            merged.append(p)
    return merged


def wrap_two_lines(text: str, max_chars: int) -> str:
    """Balance a subtitle into at most two lines."""
    if len(text) <= max_chars:
        return text
    ws = text.split()
    best, best_diff = text, 10**9
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:])
        diff = abs(len(a) - len(b))
        if diff < best_diff:
            best, best_diff = f"{a}\n{b}", diff
    return best


def overlap(a: str, b: str) -> float:
    """Overlap coefficient of Bengali words + word bigrams (detects paraphrased repetition)."""
    def feats(t):
        w = re.findall(r"[\u0980-\u09FF]+", t)
        return set(w) | set(zip(w, w[1:]))
    A, B = feats(a), feats(b)
    return len(A & B) / max(1, min(len(A), len(B)))
