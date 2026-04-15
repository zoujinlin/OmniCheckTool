"""Abstract base class for hash algorithms (Strategy Pattern).

Design rationale
----------------
Using an abstract base class enforces a uniform interface for every algorithm.
Consumers (the engine, the GUI) depend only on HashAlgorithm — concrete classes
can be added, swapped, or mocked without touching any caller.
"""

from __future__ import annotations

import abc
import os
from typing import Callable, Optional


class HashAlgorithm(abc.ABC):
    """Defines the interface every concrete hash algorithm must satisfy.

    Subclasses implement :meth:`name` and :meth:`compute`.  The chunked I/O
    helper :meth:`_chunked_read` is provided so concrete classes share the
    same memory-efficient reading loop — only the *hasher* object differs.
    """

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Return the human-readable algorithm name (e.g. ``'MD5'``)."""
        ...

    @abc.abstractmethod
    def compute(
        self,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> str:
        """Compute the digest of *file_path* and return a hex string.

        Args:
            file_path: Path to the file to hash.
            chunk_size: Bytes per read call (default 4 MiB).  Keeping this
                fixed ensures constant RAM usage regardless of file size.
            progress_callback: Callable receiving an integer 0–100 that
                represents completion percentage.  **Called from the worker
                thread** — callers must marshal GUI updates with ``after()``.

        Returns:
            Lower-case hex-encoded digest string.

        Raises:
            FileNotFoundError: *file_path* does not exist.
            PermissionError: Process lacks read access.
            OSError: Any other I/O failure.
        """
        ...

    # ------------------------------------------------------------------
    # Shared helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _file_size(path: str) -> int:
        """Return file size in bytes, or 0 when unavailable."""
        try:
            return os.path.getsize(path)
        except OSError:
            return 0
