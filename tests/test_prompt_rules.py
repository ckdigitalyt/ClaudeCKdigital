import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "longform"))
import images_cf  # noqa: E402

SPEC = {"style": "painted film still", "setting": "a zamindar kitchen in Hooghly, winter 1894",
        "characters": {"NITAI": "Nitai, a thin twelve-year-old boy, wearing a dhoti"}}


def test_period_moon_and_once_rules_reach_every_people_shot():
    p = images_cf.shot_prompt({"id": "s1", "chars": ["NITAI"], "p": "Nitai stirs a pot at the hearth"}, SPEC, Path("."))
    for rule in (images_cf.PERIOD, images_cf.NO_MOON, images_cf.ONCE):
        assert rule in p


def test_modern_setting_has_no_period_rule_and_named_moon_is_allowed():
    spec = dict(SPEC, setting="a flat in Kolkata, 2015")
    p = images_cf.shot_prompt({"id": "s1", "chars": [], "p": "the full moon over the roof"}, spec, Path("."))
    assert images_cf.PERIOD not in p
    assert images_cf.NO_MOON not in p
