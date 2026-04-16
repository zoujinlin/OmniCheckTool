"""Concrete MD5 hash algorithm implementation."""

import hashlib
import os
from typing import Callable

from algorithms.base import HashAlgorithm


class MD5Algorithm(HashAlgorithm):
    """MD5 hash using :mod:`hashlib` with fixed-chunk streaming I/O."""

    def name(self) -> str:
        return "MD5"

    def compute(
        self,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Callable[[int], None] | None = None,
    ) -> str:
        hasher = hashlib.md5()
        file_size = os.path.getsize(file_path)
        bytes_read = 0

        with open(file_path, "rb") as fh:
            while True:
                chunk = fh.read(chunk_size)
                if not chunk:
                    break
                hasher.update(chunk)
                bytes_read += len(chunk)
                if progress_callback and file_size > 0:
                    progress_callback(min(int(bytes_read * 100 / file_size), 100))

        # Guarantee 100 % even for empty files
        if progress_callback:
            progress_callback(100)

        return hasher.hexdigest()
