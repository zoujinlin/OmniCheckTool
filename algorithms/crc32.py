"""Concrete CRC32 checksum implementation."""

import os
import zlib
from typing import Callable

from algorithms.base import HashAlgorithm


class CRC32Algorithm(HashAlgorithm):
    """CRC32 checksum using :mod:`zlib` with fixed-chunk streaming I/O."""

    def name(self) -> str:
        return "CRC32"

    def compute(
        self,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Callable[[int], None] | None = None,
    ) -> str:
        crc = 0
        file_size = os.path.getsize(file_path)
        bytes_read = 0

        with open(file_path, "rb") as fh:
            while True:
                chunk = fh.read(chunk_size)
                if not chunk:
                    break
                crc = zlib.crc32(chunk, crc)
                bytes_read += len(chunk)
                if progress_callback and file_size > 0:
                    progress_callback(min(int(bytes_read * 100 / file_size), 100))

        if progress_callback:
            progress_callback(100)

        # Ensure unsigned 32-bit and format as zero-padded 8-char hex
        return f"{crc & 0xFFFFFFFF:08x}"
