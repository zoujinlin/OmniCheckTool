"""Main application window — orchestrates all components.

Architecture overview
---------------------
* ``App`` inherits from ``tkinterdnd2.TkinterDnD.Tk`` to enable native
  drag-and-drop.  CustomTkinter widgets are placed directly on this root.
* Hashing runs in a ``TaskManager``-owned ``ThreadPoolExecutor``.
  Progress callbacks post ``after()`` calls back to the main thread so
  all widget mutations stay thread-safe.
* The ``DropZone``, ``ResultPanel``, and ``HistoryPanel`` are autonomous
  CTkFrame subclasses; the ``App`` only wires their callbacks together.
"""

from __future__ import annotations

import os
import traceback
from concurrent.futures import Future
from typing import Optional

import customtkinter as ctk

try:
    import tkinterdnd2  # type: ignore[import]

    _BASE_CLASS = tkinterdnd2.TkinterDnD.Tk  # type: ignore[attr-defined]
    _DND_AVAILABLE = True
except ImportError:
    import tkinter as tk

    _BASE_CLASS = tk.Tk  # type: ignore[assignment]
    _DND_AVAILABLE = False

from algorithms.registry import list_algorithms
from core.engine import HashEngine
from core.task_manager import TaskManager
from gui.components.drop_zone import DropZone
from gui.components.history_panel import HistoryEntry, HistoryPanel
from gui.components.result_panel import ResultPanel
from utils.clipboard import copy_to_clipboard
from utils.theme import ThemeManager
from utils.validators import is_valid_hex_hash, normalise_hash


class App(_BASE_CLASS):  # type: ignore[valid-type,misc]
    """Root application window for OmniCheckTool.

    Combines TkinterDnD (for drop support) with CustomTkinter widgets
    (for modern theming).  All state mutations happen on the main thread;
    worker threads communicate via ``self.after(0, …)``.
    """

    _APP_TITLE = "OmniCheckTool"
    _MIN_WIDTH = 760
    _MIN_HEIGHT = 560
    _INITIAL_GEOMETRY = "980x700"

    def __init__(self) -> None:
        super().__init__()

        # ── CustomTkinter global settings ──────────────────────────────
        self._theme_manager = ThemeManager("System")
        ctk.set_default_color_theme("blue")

        # ── Core services ──────────────────────────────────────────────
        self._engine = HashEngine()
        self._task_manager = TaskManager(max_workers=2)
        self._current_file: Optional[str] = None
        self._active_future: Optional[Future[str]] = None

        # ── Window setup ───────────────────────────────────────────────
        self.title(self._APP_TITLE)
        self.geometry(self._INITIAL_GEOMETRY)
        self.minsize(self._MIN_WIDTH, self._MIN_HEIGHT)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # ── Build UI ───────────────────────────────────────────────────
        self._build_ui()

    # ==================================================================
    # UI construction
    # ==================================================================

    def _build_ui(self) -> None:
        # Root layout: single full-size frame so we control bg colour.
        self._root_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self._root_frame.pack(fill="both", expand=True, padx=0, pady=0)
        self._root_frame.grid_columnconfigure(0, weight=1)
        self._root_frame.grid_rowconfigure(1, weight=1)  # content expands

        self._build_header()
        self._build_content()
        self._build_history()

    # ── Header ────────────────────────────────────────────────────────

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self._root_frame, corner_radius=0, height=56)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        # App title
        ctk.CTkLabel(
            header,
            text="🔐  OmniCheckTool",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=12, sticky="w")

        # Theme toggle (right-aligned)
        theme_frame = ctk.CTkFrame(header, fg_color="transparent")
        theme_frame.grid(row=0, column=2, padx=16, pady=8, sticky="e")

        ctk.CTkLabel(
            theme_frame,
            text="☀️",
            font=ctk.CTkFont(size=14),
        ).pack(side="left", padx=(0, 4))

        self._theme_switch = ctk.CTkSwitch(
            theme_frame,
            text="",
            width=46,
            command=self._toggle_theme,
        )
        # Pre-set switch to reflect current mode.
        if self._theme_manager.current_mode == "Dark":
            self._theme_switch.select()
        self._theme_switch.pack(side="left")

        ctk.CTkLabel(
            theme_frame,
            text="🌙",
            font=ctk.CTkFont(size=14),
        ).pack(side="left", padx=(4, 0))

    # ── Main content (left + right panels) ────────────────────────────

    def _build_content(self) -> None:
        content = ctk.CTkFrame(self._root_frame, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew", padx=12, pady=(8, 4))
        content.grid_columnconfigure(0, weight=0, minsize=320)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        self._build_left_panel(content)
        self._build_right_panel(content)

    def _build_left_panel(self, parent: ctk.CTkFrame) -> None:
        left = ctk.CTkFrame(parent, corner_radius=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(0, weight=1)

        # Drop zone
        self._drop_zone = DropZone(
            left,
            on_file_selected=self._on_file_selected,
        )
        self._drop_zone.grid(
            row=0, column=0, sticky="nsew", padx=12, pady=(12, 8)
        )

        # ── Controls ────────────────────────────────────────────────
        controls = ctk.CTkFrame(left, fg_color="transparent")
        controls.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))
        controls.grid_columnconfigure(1, weight=1)

        # Algorithm selector
        ctk.CTkLabel(
            controls,
            text="Algorithm:",
            font=ctk.CTkFont(size=13),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 6), padx=(0, 8))

        self._algo_var = ctk.StringVar(value=list_algorithms()[0])
        self._algo_menu = ctk.CTkOptionMenu(
            controls,
            variable=self._algo_var,
            values=list_algorithms(),
            width=140,
        )
        self._algo_menu.grid(row=0, column=1, sticky="ew", pady=(0, 6))

        # Expected hash input
        ctk.CTkLabel(
            controls,
            text="Expected:",
            font=ctk.CTkFont(size=13),
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(0, 6), padx=(0, 8))

        self._expected_entry = ctk.CTkEntry(
            controls,
            placeholder_text="Paste expected hash (optional)…",
        )
        self._expected_entry.grid(row=1, column=1, sticky="ew", pady=(0, 6))

        # Calculate / Cancel button
        self._calc_btn = ctk.CTkButton(
            left,
            text="Calculate",
            height=38,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._on_calculate,
        )
        self._calc_btn.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))

    def _build_right_panel(self, parent: ctk.CTkFrame) -> None:
        self._result_panel = ResultPanel(
            parent,
            on_copy=self._on_copy_hash,
        )
        self._result_panel.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

    # ── History ───────────────────────────────────────────────────────

    def _build_history(self) -> None:
        self._history_panel = HistoryPanel(self._root_frame)
        self._history_panel.grid(
            row=2, column=0, sticky="ew", padx=12, pady=(4, 10)
        )

    # ==================================================================
    # Event handlers
    # ==================================================================

    def _toggle_theme(self) -> None:
        new_mode = self._theme_manager.toggle()
        # Update window background to match theme
        _ = new_mode  # mode is applied globally by ThemeManager

    def _on_file_selected(self, path: str) -> None:
        """Called by DropZone when a file is chosen via drop or browse."""
        self._current_file = path
        # Auto-trigger calculation.
        self._start_calculation()

    def _on_calculate(self) -> None:
        """Handler for the Calculate button."""
        if self._active_future is not None and not self._active_future.done():
            # Cancel running task.
            self._task_manager.cancel_active()
            self._active_future = None
            self._calc_btn.configure(text="Calculate")
            self._result_panel.set_error("Cancelled by user.")
            return

        if not self._current_file:
            self._result_panel.set_error("No file selected.")
            return

        self._start_calculation()

    def _start_calculation(self) -> None:
        """Submit a hashing job to the thread pool."""
        file_path = self._current_file
        if not file_path:
            return

        # Validate path
        if not os.path.isfile(file_path):
            self._result_panel.set_error(
                "File not found or is a directory."
            )
            return

        algorithm = self._algo_var.get()

        self._result_panel.set_calculating()
        self._calc_btn.configure(text="Cancel")

        def _progress_callback(percent: int) -> None:
            # Marshal to main thread.
            self.after(0, self._result_panel.update_progress, percent)

        def _task() -> str:
            return self._engine.compute(
                algorithm, file_path, progress_callback=_progress_callback
            )

        future: Future[str] = self._task_manager.submit(_task)
        self._active_future = future

        # Poll for completion.
        self._poll_future(future, file_path, algorithm)

    def _poll_future(
        self, future: Future[str], file_path: str, algorithm: str
    ) -> None:
        """Check if the future is done; reschedule until it is."""
        if future.cancelled():
            return

        if not future.done():
            self.after(100, self._poll_future, future, file_path, algorithm)
            return

        # Future completed (success or exception).
        self._calc_btn.configure(text="Calculate")
        self._active_future = None

        exc = future.exception()
        if exc is not None:
            # Map common OS errors to friendly messages.
            if isinstance(exc, FileNotFoundError):
                self._result_panel.set_error("File not found.")
            elif isinstance(exc, PermissionError):
                self._result_panel.set_error("Permission denied — cannot read file.")
            elif isinstance(exc, OSError):
                self._result_panel.set_error(f"I/O error: {exc.strerror}")
            else:
                self._result_panel.set_error(f"Error: {exc}")
            traceback.print_exc()
            return

        hash_value: str = future.result()
        expected: str = self._expected_entry.get().strip()

        self._result_panel.set_result(hash_value, expected or None)

        # Determine match status for history record.
        matched: Optional[bool] = None
        if expected:
            if is_valid_hex_hash(expected):
                matched = normalise_hash(hash_value) == normalise_hash(expected)
            # If expected is not valid hex, skip comparison silently.

        entry = HistoryEntry(
            file_name=os.path.basename(file_path),
            algorithm=algorithm,
            hash_value=hash_value,
            matched=matched,
        )
        self._history_panel.add_entry(entry)

    def _on_copy_hash(self, hash_value: str) -> None:
        """Copy *hash_value* to system clipboard."""
        copy_to_clipboard(hash_value, root=self)
        # Brief visual feedback.
        self.after(
            0,
            lambda: self._result_panel._copy_btn.configure(text="Copied!"),
        )
        self.after(
            1500,
            lambda: self._result_panel._copy_btn.configure(text="Copy to Clipboard"),
        )

    # ==================================================================
    # Lifecycle
    # ==================================================================

    def _on_close(self) -> None:
        """Gracefully shut down the executor before destroying the window."""
        self._task_manager.cancel_active()
        self._task_manager.shutdown(wait=False)
        self.destroy()
