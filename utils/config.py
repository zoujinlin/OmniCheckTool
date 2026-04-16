"""Persistent application configuration stored as a JSON file.

The config file lives next to the executable (or ``main.py``) so that
settings survive across launches without depending on a user-profile
directory.
"""

from __future__ import annotations

import json
import os
import sys

_CONFIG_FILENAME = "omnicheck_config.json"


def _config_path() -> str:
    """Return the absolute path to the configuration file."""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, _CONFIG_FILENAME)


def load_config() -> dict:
    """Load and return the config dict, or an empty dict on failure."""
    path = _config_path()
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg: dict) -> None:
    """Persist *cfg* to disk (best-effort, errors silenced)."""
    path = _config_path()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
