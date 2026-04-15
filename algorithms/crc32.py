"""CRC-32 checksum algorithm (concrete Strategy implementation).

CRC-32 is implemented via Python's :mod:`zlib` because it is not available
through :mod:`hashlib`.  The digest is formatted as an 8-character uppercase
hex string to match conventional CRC-32 output (e.g. ``1A2B3C4D``).
"""

from __future__ import annotations

import zlib
from typing import Callable, Optional

from algorithms.base import HashAlgorithm


class CRC32Algorithm(HashAlgorithm):
    """CRC-32 implementation using Python's standard :mod:`zlib`."""

    @property
    def name(self) -> str:
        return "CRC-32"

    def compute(
        self,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> str:
        # zlib.crc32 accumulates state via its *value* parameter.
        crc = 0
        file_size = self._file_size(file_path)
        bytes_read = 0

        with open(file_path, "rb") as fh:
            while chunk := fh.read(chunk_size):
                crc = zlib.crc32(chunk, crc)
                bytes_read += len(chunk)
                if progress_callback is not None and file_size > 0:
                    progress_callback(int(bytes_read / file_size * 100))

        if progress_callback is not None:
            progress_callback(100)

        # Mask to unsigned 32-bit and format as 8-char uppercase hex.
        return f"{crc & 0xFFFFFFFF:08X}"
