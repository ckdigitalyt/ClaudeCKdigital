import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/short"))
import make_short as ms  # noqa: E402


def test_cy_holds_the_top_or_bottom_edge_at_every_zoom(monkeypatch):
    """Heads were cut because "focus" does nothing at zoom 1 (kitchen video, 25 Dec 2026)."""
    monkeypatch.setattr(ms, "W", 1920)
    monkeypatch.setattr(ms, "H", 1080)
    base = Image.new("RGB", (int(1920 * 1.22), int(1080 * 1.22)))
    for move in ("push", "pull", "punch", "pan_left"):
        for p in (0.0, 0.5, 1.0):
            for want in (0.0, 1.0):
                _, cy, z = ms.view({"move": move, "cy": want}, base, p)
                half = ms.H / z / 2
                edge = cy * base.height - half if want == 0 else cy * base.height + half
                assert abs(edge - want * base.height) < 0.01
