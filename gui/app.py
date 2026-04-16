"""Main application window — wires together all GUI components and core services.

Threading model
───────────────
The GUI runs on the Tk main loop.  All hash computations are submitted to a
:class:`~core.task_manager.TaskManager` backed by a
:class:`~concurrent.futures.ThreadPoolExecutor`.  Progress callbacks originate
in the worker thread and are marshalled back to the main loop via
``widget.after()``, ensuring thread-safe UI updates.
"""

from __future__ import annotations

import os
from concurrent.futures import Future
from datetime import datetime
from typing import Any

import customtkinter as ctk

from algorithms import create_default_registry
from core.engine import HashEngine
from core.task_manager import TaskManager
from gui.components.controls import ControlsPanel
from gui.components.drop_zone import DropZone
from gui.components.help_dialog import HelpDialog
from gui.components.history_panel import HistoryEntry, HistoryPanel
from gui.components.result_panel import ResultPanel
from gui.components.settings_dialog import SettingsDialog
from gui.theme import ThemeManager
from i18n.locale_manager import LocaleManager
from utils.clipboard import copy_to_clipboard
from utils.config import load_config, save_config
from utils.file_utils import collect_files, validate_file_path, validate_path
from version import APP_NAME, __version__

# ── Optional drag-and-drop root window ───────────────────────────────
try:
    from tkinterdnd2 import TkinterDnD

    class _BaseCTk(ctk.CTk, TkinterDnD.DnDWrapper):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, **kwargs)
            self.TkdndVersion = TkinterDnD._require(self)

except Exception:
    _BaseCTk = ctk.CTk  # type: ignore[misc,assignment]


class App(_BaseCTk):
    """OmniCheckTool main window."""

    def __init__(self) -> None:
        cfg = load_config()
        LocaleManager.initialize(cfg.get("language", "en"))
        ThemeManager.initialize()
        super().__init__()

        self.title(f"{APP_NAME} v{__version__}")
        self.geometry("800x780")
        self.minsize(700, 680)

        # Core services
        self._registry = create_default_registry()
        self._engine = HashEngine(self._registry)
        self._task_manager = TaskManager(self._engine)

        # State
        self._current_file: str = ""
        self._current_folder: str = ""
        self._batch_files: list[str] = []
        self._computing: bool = False
        self._batch_done_count: int = 0
        self._batch_total: int = 0

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Register for language changes — rebuild translatable labels
        LocaleManager.on_change(lambda _locale: self._refresh_locale())

    # ── UI construction ──────────────────────────────────────────────

    def _build_ui(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Title bar
        title_row = ctk.CTkFrame(container, fg_color="transparent")
        title_row.pack(fill="x", pady=(0, 12))

        self._title_label = ctk.CTkLabel(
            title_row,
            text=f"{APP_NAME}",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        self._title_label.pack(side="left")

        self._version_label = ctk.CTkLabel(
            title_row,
            text=f"v{__version__}",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray50"),
        )
        self._version_label.pack(side="left", padx=(8, 0), pady=(6, 0))

        # Toolbar buttons (right side): Help, Settings, Theme
        self._help_btn = ctk.CTkButton(
            title_row,
            text=LocaleManager.get("help"),
            width=80,
            command=self._show_help,
        )
        self._help_btn.pack(side="right", padx=(4, 0))

        self._settings_btn = ctk.CTkButton(
            title_row,
            text=LocaleManager.get("settings"),
            width=80,
            command=self._show_settings,
        )
        self._settings_btn.pack(side="right", padx=(4, 0))

        self._theme_btn = ctk.CTkButton(
            title_row,
            text=self._theme_button_text(),
            width=90,
            command=self._toggle_theme,
        )
        self._theme_btn.pack(side="right", padx=(4, 0))

        # Drop zone (now supports folders)
        self._drop_zone = DropZone(
            container,
            on_file_selected=self._on_file_selected,
            on_folder_selected=self._on_folder_selected,
        )
        self._drop_zone.pack(fill="x", pady=(0, 12))

        # Controls (algorithm, expected hash, calculate)
        self._controls = ControlsPanel(
            container,
            algorithm_names=self._registry.names(),
            on_calculate=self._on_calculate,
        )
        self._controls.pack(fill="x", pady=(0, 12))

        # Result panel
        self._result = ResultPanel(container, on_copy=self._copy)
        self._result.pack(fill="both", expand=True, pady=(0, 12))

        # History panel
        self._history = HistoryPanel(container)
        self._history.pack(fill="both", expand=True)

    # ── Locale refresh ───────────────────────────────────────────────

    def _refresh_locale(self) -> None:
        """Update all translatable text after a language change."""
        self._theme_btn.configure(text=self._theme_button_text())
        self._settings_btn.configure(text=LocaleManager.get("settings"))
        self._help_btn.configure(text=LocaleManager.get("help"))

    # ── Event handlers ───────────────────────────────────────────────

    def _on_file_selected(self, path: str) -> None:
        error = validate_file_path(path)
        if error:
            self._result.set_error(error)
            return
        self._current_file = path
        self._current_folder = ""
        self._batch_files = []
        self._on_calculate()

    def _on_folder_selected(self, path: str) -> None:
        error = validate_path(path)
        if error:
            self._result.set_error(error)
            return
        files = collect_files(path)
        if not files:
            self._result.set_error(LocaleManager.get("no_files_in_folder"))
            return
        self._current_folder = path
        self._current_file = ""
        self._batch_files = files
        self._on_calculate_batch()

    def _on_calculate(self) -> None:
        if self._computing:
            return

        # If we have a batch pending, run batch
        if self._batch_files:
            self._on_calculate_batch()
            return

        if not self._current_file:
            return

        error = validate_file_path(self._current_file)
        if error:
            self._result.set_error(error)
            return

        self._computing = True
        self._controls.set_enabled(False)
        self._result.set_calculating()

        algo_name = self._controls.selected_algorithm

        def _progress(value: int) -> None:
            self.after(0, self._result.set_progress, value)

        future = self._task_manager.submit(
            self._current_file, algo_name, progress_callback=_progress,
        )
        future.add_done_callback(self._on_future_done)

    def _on_future_done(self, future: Future[str]) -> None:
        self.after(0, self._handle_result, future)

    def _handle_result(self, future: Future[str]) -> None:
        self._computing = False
        self._controls.set_enabled(True)

        algo_name = self._controls.selected_algorithm
        expected = self._controls.expected_hash
        filename = os.path.basename(self._current_file)

        try:
            hash_value = future.result()
            self._result.set_result(hash_value, expected)

            status = "done"
            if expected:
                status = "match" if hash_value.lower() == expected.lower() else "mismatch"

            self._history.add_entry(
                HistoryEntry(
                    filename=filename,
                    algorithm=algo_name,
                    hash_value=hash_value,
                    status=status,
                    timestamp=datetime.now(),
                ),
            )
        except Exception as exc:
            error_msg = str(exc) or "Unknown error"
            self._result.set_error(error_msg)
            self._history.add_entry(
                HistoryEntry(
                    filename=filename,
                    algorithm=algo_name,
                    hash_value=error_msg,
                    status="error",
                    timestamp=datetime.now(),
                ),
            )

    # ── Batch (folder) processing ────────────────────────────────────

    def _on_calculate_batch(self) -> None:
        if self._computing or not self._batch_files:
            return

        self._computing = True
        self._controls.set_enabled(False)
        self._result.set_calculating()
        self._batch_done_count = 0
        self._batch_total = len(self._batch_files)

        algo_name = self._controls.selected_algorithm

        # Process files one at a time sequentially to avoid flooding the pool
        self._batch_queue = list(self._batch_files)
        self._batch_algo = algo_name
        self._process_next_batch_file()

    def _process_next_batch_file(self) -> None:
        if not self._batch_queue:
            # All done
            self._computing = False
            self._controls.set_enabled(True)
            self._result.set_batch_done(self._batch_done_count, self._batch_total)
            return

        file_path = self._batch_queue.pop(0)
        self._result.set_batch_progress(
            self._batch_done_count + 1, self._batch_total,
        )

        future = self._task_manager.submit(file_path, self._batch_algo)
        future.add_done_callback(
            lambda f, fp=file_path: self.after(0, self._handle_batch_result, f, fp),
        )

    def _handle_batch_result(self, future: Future[str], file_path: str) -> None:
        algo_name = self._batch_algo
        filename = os.path.basename(file_path)

        try:
            hash_value = future.result()
            self._batch_done_count += 1
            self._result.add_file_result(filename, hash_value, "done")
            self._history.add_entry(
                HistoryEntry(
                    filename=filename,
                    algorithm=algo_name,
                    hash_value=hash_value,
                    status="done",
                    timestamp=datetime.now(),
                ),
            )
        except Exception as exc:
            self._batch_done_count += 1
            error_msg = str(exc) or "Unknown error"
            self._result.add_file_result(filename, error_msg, "error")
            self._history.add_entry(
                HistoryEntry(
                    filename=filename,
                    algorithm=algo_name,
                    hash_value=error_msg,
                    status="error",
                    timestamp=datetime.now(),
                ),
            )

        # Process next
        self._process_next_batch_file()

    # ── Actions ──────────────────────────────────────────────────────

    def _copy(self, text: str) -> None:
        copy_to_clipboard(self, text)

    def _toggle_theme(self) -> None:
        ThemeManager.toggle()
        self._theme_btn.configure(text=self._theme_button_text())

    @staticmethod
    def _theme_button_text() -> str:
        return LocaleManager.get(
            "theme_dark" if ThemeManager.current() == "dark" else "theme_light",
        )

    def _show_settings(self) -> None:
        SettingsDialog(self)

    def _show_help(self) -> None:
        HelpDialog(self)

    def _on_close(self) -> None:
        self._task_manager.shutdown()
        self.destroy()
