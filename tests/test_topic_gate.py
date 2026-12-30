import sys
from pathlib import Path

LF = Path(__file__).resolve().parents[1] / "tools" / "longform"
sys.path.insert(0, str(LF))
import topic_gate  # noqa: E402

GOOD = """lane: everyday-life
reviewed: 2026-12-26
proof: Wgt6Z6ti1ko | A | 2560 subs | 562,021 views | 2026-12-08
proof: zyIUIwBk2W8 | B | 601 subs | 199372 views | 2026-12-22
- proof: NSpmLVGM4lY | C | 647 subs | 84094 views | 2026-12-09
failed: 4 of 11
promise: how people bathed without soap 150 years ago
opens on: a man washing his hair with clay at the pond, 150 years ago
"""


def test_a_proven_topic_passes():
    assert topic_gate.problems(GOOD) == []


def test_weak_topics_are_stopped():
    for old, new in ((" everyday-life", " ghost"), ("proof: Wgt", "note: Wgt"), ("| C |", "| B |"), ("601 subs", "120000 subs"), ("84094", "694"),
                     ("2026-12-09", "2026-10-01"), ("4 of 11", "8 of 11"), ("failed: 4 of 11", ""), ("opens on:", "later:"), ("reviewed:", "x:")):
        assert old in GOOD and topic_gate.problems(GOOD.replace(old, new)), old


def test_the_ice_review_would_not_pass_today():
    assert topic_gate.check("borofer_jahaj")


def test_the_build_asks_the_gate_before_buying_a_new_voice():
    src = (LF / "build_episode.py").read_text()
    assert src.index("topic_check(ep_path.stem)") < src.index("voiced = voice(ep, out)")


PACK = """rival: Wgt6Z6ti1ko | বাংলার প্রথম রেলগাড়ি কীভাবে চলেছিল
titles tried: 12
thumbnails tried: 5
title: রেললাইন তৈরি, রেলগাড়িটাই নেই! বাংলার প্রথম ট্রেন তবু ছাড়লো কীভাবে?
thumbnail words: কামরা সমুদ্রে!
runner-up: another title | words
pair score: 23 of 25
"""


def test_title_and_thumbnail_are_decided_before_the_voice():
    assert topic_gate.packaging_problems(PACK) == []
    for old, new in (("tried: 12", "tried: 3"), ("tried: 5", "tried: 1"), ("23 of", "17 of"), ("কামরা সমুদ্রে", "প্রথম ট্রেন"), ("rival:", "x:"),
                     ("runner-up:", "x:"), ("| বাংলার", "| তৈরি রেলগাড়িটাই নেই বাংলার"), ("কামরা সমুদ্রে!", "এক দুই তিন চার পাঁচ ছয়"),
                     ("তবু ছাড়লো", "তবু ছাড়লো " + "ক" * 60)):
        assert old in PACK and topic_gate.packaging_problems(PACK.replace(old, new)), old


def test_the_gate_checks_both():
    assert any("titles tried" in p for p in topic_gate.check("saban_shampoo"))
