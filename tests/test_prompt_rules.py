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


def test_a_shot_abroad_drops_the_bengal_rule_and_an_old_shot_can_ask_for_the_period_rule():
    spec = dict(SPEC, setting="Bengal and Boston, each picture in its own period")
    lake = images_cf.shot_prompt({"id": "s1", "abroad": True, "p": "a man cuts ice on a snowy lake"}, spec, Path("."))
    assert images_cf.CULTURE not in lake and images_cf.ANATOMY in lake
    ghat = images_cf.shot_prompt({"id": "s2", "period": True, "p": "a porter on the ghat in 1833"}, spec, Path("."))
    assert images_cf.CULTURE in ghat and images_cf.PERIOD in ghat


def test_lean_prompt_names_only_what_should_be_seen():
    """25 Dec 2026: "no glass window panes", "no snow", "except tulsi beads" painted exactly those things."""
    spec = {"prompt_mode": "lean", "style": "Oil painting", "paint_setting": "Rural Bengal, 1926",
            "characters": {"T": "Thakuma, sixty-five, in a white sari"}, "scenes": []}
    p = images_cf.shot_prompt({"id": "a", "chars": ["T"], "p": "Thakuma sits by the oven"}, spec, None)
    assert "Image 1 is Thakuma" in p and "sits by the oven" in p and "1926" in p
    assert not any(w in p.lower() for w in (" no ", "never", "without", "moon", "snow", "glass", "beads"))


def test_prompt_risks_flag_unnumbered_groups_and_big_counts_only():
    assert images_cf.prompt_risks("A ferry full of passengers on the river")
    assert images_cf.prompt_risks("three horse carriages stand in a row")
    assert not images_cf.prompt_risks("two farmers in white dhotis stand looking at one iron rail")
    assert not images_cf.prompt_risks("one boatman at the stern oar, flat green bank")


def test_empty_scenes_ask_for_no_faces():
    """28 Dec 2026: "true-to-life Bengali faces" in the style line put stray men into twelve empty picnic scenes."""
    spec = {"prompt_mode": "lean", "style": "Oil painting, soft light, true-to-life Bengali faces", "characters": {}, "scenes": []}
    assert "face" not in images_cf.shot_prompt({"id": "a", "p": "an empty cane chair on pale sand"}, spec, None).lower()
    assert "Bengali faces" in images_cf.shot_prompt({"id": "b", "p": "one old man on pale sand"}, spec, None)


def test_a_new_film_may_not_show_hands_in_most_pictures():
    hand = {"p": "the old woman holds a lamp in her right hand"}
    calm = {"p": "the old woman, a shawl covering both arms, seen from the chest up"}
    shots = lambda a, b: [{"id": f"s{i}", **(hand if i < a else calm)} for i in range(a + b)]
    assert images_cf.too_many_hands(shots(8, 8))
    assert not images_cf.too_many_hands(shots(4, 12))
    assert not images_cf.too_many_hands([{"id": "s1", "p": "a brass bowl on a mat"}] * 30)
