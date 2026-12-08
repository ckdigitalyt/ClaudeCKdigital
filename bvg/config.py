"""Configuration loading with environment-variable overrides."""
from __future__ import annotations

import copy
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
DATA = ROOT / "data"


def _coerce(value: str, like):
    if isinstance(like, bool):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    if isinstance(like, int) and not isinstance(like, bool):
        return int(value)
    if isinstance(like, float):
        return float(value)
    if isinstance(like, list):
        return [v.strip() for v in value.split(",") if v.strip()]
    if like is None:
        if value.strip().lower() in {"", "null", "none"}:
            return None
        try:
            return int(value)
        except ValueError:
            return value
    return value


class Config(dict):
    """dict with attribute access for sections: cfg.video['fps'] or cfg['video']['fps']."""

    def __getattr__(self, item):
        try:
            return self[item]
        except KeyError as e:  # pragma: no cover
            raise AttributeError(item) from e


def load_config(path: str | os.PathLike | None = None) -> Config:
    path = Path(path) if path else ROOT / "config.yaml"
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    cfg = copy.deepcopy(raw)
    for section, values in raw.items():
        if not isinstance(values, dict):
            continue
        for key, default in values.items():
            env = f"BVG_{section}_{key}".upper()
            if env in os.environ:
                cfg[section][key] = _coerce(os.environ[env], default)
    return Config(cfg)
