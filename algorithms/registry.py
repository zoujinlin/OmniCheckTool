"""Algorithm registry — maps display names to HashAlgorithm instances.

The registry decouples algorithm discovery from concrete class imports.
To register a new algorithm:
  1. Implement a HashAlgorithm subclass (e.g. algorithms/sha512.py).
  2. Import it here and add an entry to ``REGISTRY``.

That is the *only* place that needs to change.
"""

from __future__ import annotations

from algorithms.base import HashAlgorithm
from algorithms.crc32 import CRC32Algorithm
from algorithms.md5 import MD5Algorithm
from algorithms.sha1 import SHA1Algorithm
from algorithms.sha256 import SHA256Algorithm

# Ordered dict preserves insertion order → drives the UI dropdown order.
REGISTRY: dict[str, HashAlgorithm] = {
    "MD5": MD5Algorithm(),
    "SHA-1": SHA1Algorithm(),
    "SHA-256": SHA256Algorithm(),
    "CRC-32": CRC32Algorithm(),
}


def get_algorithm(name: str) -> HashAlgorithm:
    """Return the algorithm instance for *name*.

    Raises:
        KeyError: *name* is not registered.
    """
    try:
        return REGISTRY[name]
    except KeyError:
        available = ", ".join(REGISTRY)
        raise KeyError(
            f"Unknown algorithm {name!r}. Available: {available}"
        ) from None


def list_algorithms() -> list[str]:
    """Return the list of registered algorithm names in registry order."""
    return list(REGISTRY.keys())
