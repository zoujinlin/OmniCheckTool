"""Hashing engine — thin orchestration layer between the registry and I/O.

The engine is intentionally stateless; it just delegates to the correct
algorithm and wires up the progress callback.
"""

from __future__ import annotations

from typing import Callable, Optional

from algorithms.registry import get_algorithm


class HashEngine:
    """Orchestrates hash computation using a registered algorithm.

    Usage::

        engine = HashEngine()
        result = engine.compute("MD5", "/path/to/file", progress_callback=cb)
    """

    def compute(
        self,
        algorithm_name: str,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> str:
        """Compute the hash of *file_path* with the named algorithm.

        Args:
            algorithm_name: Key registered in ``REGISTRY`` (e.g. ``'MD5'``).
            file_path: Path to the target file.
            chunk_size: Read buffer size in bytes (default 4 MiB).
            progress_callback: Optional 0–100 integer callback executed on
                               the worker thread — marshal to the GUI thread
                               with ``widget.after()``.

        Returns:
            Lower-case hex digest string.
        """
        algo = get_algorithm(algorithm_name)
        return algo.compute(file_path, chunk_size, progress_callback)
