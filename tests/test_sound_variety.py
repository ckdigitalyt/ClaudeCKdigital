"""One recording is not heard twice the same way in a film (31 Dec 2026)."""
import numpy as np

from bvg import score


def test_repeats_differ():
    rng, heard = np.random.default_rng(1), {}
    n = len(score._variants("sfx", "footsteps"))
    takes = [score.sound("footsteps", None, 0, rng, heard) for _ in range(n + 1)]
    assert len({x.tobytes() for x in takes}) == n + 1


def test_a_named_take_is_used():
    rng = np.random.default_rng(1)
    a = score.sound("jackal", None, 0, rng, {}, take="owl")
    assert np.array_equal(a, score._asset(str(score.ASSETS / "sfx" / "owl.mp3")))
