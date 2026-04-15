"""Task manager — wraps ThreadPoolExecutor for background hash jobs.

Threading model
---------------
All CPU-bound hashing runs in a ``ThreadPoolExecutor`` so the tkinter main
loop never blocks.  Each ``submit()`` call returns a ``Future`` that the GUI
can use to check completion or request cancellation.

Cancellation caveat: Python threads cannot be forcibly killed.  If the Future
is cancelled *before* execution starts, the worker will never run.  If already
running, the worker finishes naturally but the result is discarded by the GUI
once it detects a cancelled future.
"""

from __future__ import annotations

import concurrent.futures
from typing import Any, Callable, Optional


class TaskManager:
    """Manages a shared ThreadPoolExecutor for hash computation tasks.

    Args:
        max_workers: Maximum concurrent worker threads (default 4).
    """

    def __init__(self, max_workers: int = 4) -> None:
        # A single executor is shared across all tasks to cap resource usage.
        self._executor: concurrent.futures.ThreadPoolExecutor = (
            concurrent.futures.ThreadPoolExecutor(max_workers=max_workers)
        )
        self._active_future: Optional[concurrent.futures.Future[Any]] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def submit(
        self,
        fn: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> concurrent.futures.Future[Any]:
        """Submit *fn* to the executor and track it as the active task.

        Any previously tracked active future is replaced — callers should
        cancel the old future before submitting a new one if desired.
        """
        future = self._executor.submit(fn, *args, **kwargs)
        self._active_future = future
        return future

    def cancel_active(self) -> bool:
        """Attempt to cancel the currently tracked future.

        Returns:
            ``True`` if the future was cancelled, ``False`` if it was already
            running or finished.
        """
        if self._active_future is not None:
            return self._active_future.cancel()
        return False

    @property
    def active_future(self) -> Optional[concurrent.futures.Future[Any]]:
        """The most recently submitted future, or ``None``."""
        return self._active_future

    def shutdown(self, wait: bool = True) -> None:
        """Shut down the executor, optionally waiting for running tasks."""
        self._executor.shutdown(wait=wait)
