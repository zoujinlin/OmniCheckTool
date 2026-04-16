"""Hash-string validators and normalizers."""

from __future__ import annotations

import re


def is_valid_hex_hash(value: str) -> bool:
    """Return ``True`` if *value* looks like a hexadecimal hash digest."""
    return bool(re.fullmatch(r"[0-9a-fA-F]+", value.strip()))


def normalize_hash(value: str) -> str:
    """Strip whitespace and lower-case a hash string for comparison."""
    return value.strip().lower()
