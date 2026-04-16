"""Hashing engine — thin facade that delegates to the algorithm registry."""

from __future__ import annotations

from typing import Callable

from algorithms.registry import AlgorithmRegistry


class HashEngine:
    """Orchestrates hash computation by resolving algorithms from the registry."""

    def __init__(self, registry: AlgorithmRegistry) -> None:
        self._registry = registry

    def compute(
        self,
        file_path: str,
        algorithm_name: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Callable[[int], None] | None = None,
    ) -> str:
        """Resolve *algorithm_name* and compute the hash of *file_path*.

        This method is designed to run in a **worker thread** — it performs
        blocking file I/O and CPU-bound hashing.
        """
        algorithm = self._registry.get(algorithm_name)
        return algorithm.compute(file_path, chunk_size, progress_callback)
