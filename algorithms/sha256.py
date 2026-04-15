"""SHA-256 hash algorithm (concrete Strategy implementation)."""

from __future__ import annotations

import hashlib
from typing import Callable, Optional

from algorithms.base import HashAlgorithm


class SHA256Algorithm(HashAlgorithm):
    """SHA-256 implementation using Python's standard :mod:`hashlib`."""

    @property
    def name(self) -> str:
        return "SHA-256"

    def compute(
        self,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> str:
        hasher = hashlib.sha256()
        file_size = self._file_size(file_path)
        bytes_read = 0

        with open(file_path, "rb") as fh:
            while chunk := fh.read(chunk_size):
                hasher.update(chunk)
                bytes_read += len(chunk)
                if progress_callback is not None and file_size > 0:
                    progress_callback(int(bytes_read / file_size * 100))

        if progress_callback is not None:
            progress_callback(100)

        return hasher.hexdigest()
