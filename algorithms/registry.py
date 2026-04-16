"""Algorithm registry — central lookup for available hash strategies.

To add a new algorithm:
1. Create a subclass of ``HashAlgorithm`` in ``algorithms/``.
2. Call ``registry.register(YourAlgorithm())`` in
   ``algorithms/__init__.py::create_default_registry``.
"""

from __future__ import annotations

from algorithms.base import HashAlgorithm


class AlgorithmRegistry:
    """Thread-safe, name-keyed store of :class:`HashAlgorithm` instances."""

    def __init__(self) -> None:
        self._algorithms: dict[str, HashAlgorithm] = {}

    def register(self, algorithm: HashAlgorithm) -> None:
        """Register *algorithm* under its :meth:`~HashAlgorithm.name`."""
        self._algorithms[algorithm.name()] = algorithm

    def get(self, name: str) -> HashAlgorithm:
        """Return the algorithm registered under *name*, or raise ``KeyError``."""
        if name not in self._algorithms:
            raise KeyError(f"Algorithm '{name}' is not registered.")
        return self._algorithms[name]

    def names(self) -> list[str]:
        """Return a list of all registered algorithm names."""
        return list(self._algorithms.keys())
