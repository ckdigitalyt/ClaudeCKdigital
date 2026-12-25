"""A picture retouched by hand is the one that ends up in the video, whatever a cache holds."""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_retouched_pictures_win_over_the_cache(tmp_path):
    lf = tmp_path / "tools" / "longform"
    (lf / "retouched" / "ep").mkdir(parents=True)
    shutil.copy(ROOT / "tools/longform/fill_from_sheets.sh", lf)
    (lf / "retouched" / "ep" / "s01.jpg").write_bytes(b"clean")
    img = tmp_path / "img"
    img.mkdir()
    (img / "s01.jpg").write_bytes(b"old")
    (img / "s02.jpg").write_bytes(b"other")
    # a stand-in git that fails: the retouched pictures must arrive even when the reviewed sheets cannot be fetched
    fake = tmp_path / "bin"
    fake.mkdir()
    for name in ("git", "sleep"):
        (fake / name).write_text("#!/bin/sh\nexit 1\n" if name == "git" else "#!/bin/sh\nexit 0\n")
        (fake / name).chmod(0o755)
    subprocess.run(["bash", "tools/longform/fill_from_sheets.sh", "ep", str(img)], cwd=tmp_path, check=True,
                   env={"PATH": f"{fake}:/usr/bin:/bin"})
    assert (img / "s01.jpg").read_bytes() == b"clean"
    assert (img / "s02.jpg").read_bytes() == b"other"
