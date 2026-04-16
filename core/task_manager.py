"""Task manager — offloads hash computations to a background thread pool.

Uses :class:`concurrent.futures.ThreadPoolExecutor` so the GUI main loop is
never blocked by file I/O or CPU-bound hashing.
"""

from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable

from core.engine import HashEngine


class TaskManager:
    """Submit, track, and cancel asynchronous hash tasks."""

    def __init__(self, engine: HashEngine, max_workers: int = 2) -> None:
        self._engine = engine
        self._executor = ThreadPoolExecutor(max_workers=max_workers)

    def submit(
        self,
        file_path: str,
        algorithm_name: str,
        progress_callback: Callable[[int], None] | None = None,
    ) -> Future[str]:
        """Submit a hash computation and return a :class:`~concurrent.futures.Future`.

        *progress_callback* is invoked **from the worker thread** with an
        ``int`` in ``[0, 100]``.  The caller is responsible for marshalling
        updates to the GUI thread (e.g. via ``widget.after()``).
        """
        return self._executor.submit(
            self._engine.compute,
            file_path,
            algorithm_name,
            4 * 1024 * 1024,
            progress_callback,
        )

    def shutdown(self) -> None:
        """Gracefully shut down the thread pool (non-blocking)."""
        self._executor.shutdown(wait=False)
