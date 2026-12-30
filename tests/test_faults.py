"""The fault ledger (AUTOPILOT.md): every fault that got past our own review keeps a working guard."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAULTS = json.loads((ROOT / "tools/longform/faults.json").read_text())


def test_every_fault_has_its_guard():
    missing = [f["fault"] for f in FAULTS if f["guard_words"] not in (ROOT / f["guard_file"]).read_text()]
    assert not missing, f"guard removed or never written: {missing}"


def test_a_fault_that_came_back_twice_is_blocked_in_code():
    weak = [f["fault"] for f in FAULTS if f["again"] >= 2 and not (f["blocks_in_code"] and f["guard_file"].endswith(".py"))]
    assert not weak, f"came back twice, needs a check that blocks: {weak}"
