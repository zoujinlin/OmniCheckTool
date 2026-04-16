"""Abstract base class for hash algorithms (Strategy Pattern).

Every concrete algorithm must subclass ``HashAlgorithm`` and implement
:meth:`name` and :meth:`compute`.  The ``compute`` method performs chunked
I/O so that arbitrarily large files can be hashed without loading them
entirely into memory.
"""

from abc import ABC, abstractmethod
from typing import Callable


class HashAlgorithm(ABC):
    """Interface that every hash algorithm plug-in must satisfy."""

    @abstractmethod
    def name(self) -> str:
        """Return the human-readable algorithm name (e.g. ``'MD5'``)."""
        ...

    @abstractmethod
    def compute(
        self,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Callable[[int], None] | None = None,
    ) -> str:
        """Hash *file_path* and return the hex-digest string.

        Parameters
        ----------
        file_path:
            Absolute path to the file to hash.
        chunk_size:
            Bytes read per iteration (default 4 MiB).  Keeps memory usage
            constant regardless of file size.
        progress_callback:
            Optional callable invoked with an ``int`` in ``[0, 100]``
            representing completion percentage.  Called from the **worker
            thread** — callers must marshal to the GUI thread if needed.
        """
        ...
