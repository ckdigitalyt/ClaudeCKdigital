"""A build never paints over a picture that was approved at review, whatever prompt note lies beside it."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "longform"))
import images_cf as c


def test_an_approved_picture_is_not_repainted(tmp_path, monkeypatch):
    lf = tmp_path / "lf"
    (lf / "reviewed").mkdir(parents=True)
    monkeypatch.setattr(c, "__file__", str(lf / "images_cf.py"))
    spec = {"scenes": [{"shots": [{"id": "s01", "p": "new text"}, {"id": "s02", "p": "new text"}, {"id": "s03", "p": "x"}]}]}
    out = tmp_path / "img"
    out.mkdir()
    for i in ("s01", "s02"):
        (out / f"{i}.jpg").write_bytes(i.encode())
        (out / f"{i}.txt").write_text("old text")
    (lf / "reviewed" / "ep.json").write_text(json.dumps({"s01": hashlib.sha1(b"s01").hexdigest()}))
    assert c.missing(spec, out, "ep") == ["s02", "s03"]  # s01 approved: kept; s02 stale; s03 absent
