"""CLI:  python -m bvg run [--topic "..."] [--workdir DIR] [--upload] [--revoice] [--minutes N]"""
from __future__ import annotations

import argparse
import logging
import os
import sys

from .config import load_config


def main(argv=None):
    ap = argparse.ArgumentParser(prog="bvg", description="Automatic Bengali story-video generator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="generate (and optionally upload) one video end to end")
    r.add_argument("--topic", help="override the topic (otherwise next unused topic)")
    r.add_argument("--workdir", help="working/output directory (re-use to resume)")
    r.add_argument("--upload", action="store_true", help="upload to YouTube if QA passes")
    r.add_argument("--revoice", action="store_true",
                   help="re-generate only the narration (current TTS engine chain) and re-render the video")
    r.add_argument("--minutes", type=float, help="override target length")
    r.add_argument("--config", help="path to config.yaml")
    args = ap.parse_args(argv)

    logging.basicConfig(level=os.environ.get("LOGLEVEL", "INFO"),
                        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s", datefmt="%H:%M:%S")
    cfg = load_config(args.config)
    if args.minutes:
        cfg["video"]["target_minutes"] = args.minutes
        cfg["video"]["min_minutes"] = min(cfg["video"]["min_minutes"], args.minutes * 0.6)
    from .pipeline import run

    report = run(cfg, topic=args.topic, workdir=args.workdir, do_upload=args.upload,
                 revoice=args.revoice)
    print(f"\nResult: {'PASS' if report['passed'] else 'FAIL'} – report: {report['workdir']}/report.md")
    if report.get("video_id"):
        print(f"YouTube: https://youtu.be/{report['video_id']}")
    return 0 if report["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
