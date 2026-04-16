"""Drag-and-drop zone with browse-button fallback.

Supports both files and folders.  If a folder is dropped or selected,
the callback receives the folder path so the caller can enumerate its
contents.

If ``tkinterdnd2`` is installed **and** the Tk root was initialised with DnD
support, items can be dragged directly onto the zone.  Otherwise the user
clicks one of the browse buttons (always available).
"""

from __future__ import annotations

import os
from tkinter import filedialog
from typing import Callable

import customtkinter as ctk

from i18n.locale_manager import LocaleManager
from utils.file_utils import collect_files

# Conditional DnD support — graceful degradation when unavailable.
try:
    from tkinterdnd2 import DND_FILES

    _DND_AVAILABLE = True
except ImportError:
    _DND_AVAILABLE = False


class DropZone(ctk.CTkFrame):
    """File / folder selection widget with optional drag-and-drop."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_file_selected: Callable[[str], None],
        on_folder_selected: Callable[[str], None] | None = None,
        **kwargs: object,
    ) -> None:
        super().__init__(master, **kwargs)
        self._on_file_selected = on_file_selected
        self._on_folder_selected = on_folder_selected
        self._selected_name: str | None = None
        self._is_folder: bool = False
        self._folder_count: int = 0
        self._setup_ui()
        self._setup_dnd()
        LocaleManager.on_change(lambda _l: self._refresh_locale())

    # ── UI ────────────────────────────────────────────────────────────

    def _setup_ui(self) -> None:
        self.configure(
            height=140,
            corner_radius=12,
            border_width=2,
            border_color=("gray70", "gray30"),
        )
        self.pack_propagate(False)

        self._icon_label = ctk.CTkLabel(
            self, text="\U0001F4C2", font=ctk.CTkFont(size=32),
        )
        self._icon_label.pack(pady=(18, 5))

        self._text_label = ctk.CTkLabel(
            self,
            text=self._hint_text(),
            font=ctk.CTkFont(size=13),
            text_color=("gray40", "gray60"),
        )
        self._text_label.pack()

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(pady=(8, 12))

        self._browse_file_btn = ctk.CTkButton(
            btn_row, text=LocaleManager.get("browse_file"),
            width=100, command=self._browse_file,
        )
        self._browse_file_btn.pack(side="left", padx=(0, 8))

        self._browse_folder_btn = ctk.CTkButton(
            btn_row, text=LocaleManager.get("browse_folder"),
            width=100, command=self._browse_folder,
        )
        self._browse_folder_btn.pack(side="left")

        for widget in (self, self._icon_label, self._text_label):
            widget.bind("<Button-1>", lambda _e: self._browse_file())

    @staticmethod
    def _hint_text() -> str:
        key = "drop_hint_dnd_folder" if _DND_AVAILABLE else "drop_hint_browse_folder"
        return LocaleManager.get(key)

    def _refresh_locale(self) -> None:
        self._browse_file_btn.configure(text=LocaleManager.get("browse_file"))
        self._browse_folder_btn.configure(text=LocaleManager.get("browse_folder"))
        if self._selected_name:
            if self._is_folder:
                self._text_label.configure(
                    text=LocaleManager.get("drop_selected_folder").format(
                        name=self._selected_name, count=self._folder_count,
                    ),
                )
            else:
                self._text_label.configure(
                    text=LocaleManager.get("drop_selected").format(name=self._selected_name),
                )
        else:
            self._text_label.configure(text=self._hint_text())

    # ── Drag-and-drop wiring ─────────────────────────────────────────

    def _setup_dnd(self) -> None:
        if not _DND_AVAILABLE:
            return
        try:
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_drop)
            self.dnd_bind("<<DragEnter>>", self._on_drag_enter)
            self.dnd_bind("<<DragLeave>>", self._on_drag_leave)
        except Exception:
            pass

    def _on_drop(self, event: object) -> None:
        path: str = getattr(event, "data", "").strip()
        if path.startswith("{") and path.endswith("}"):
            path = path[1:-1]
        if os.path.isdir(path):
            self._show_selected_folder(path)
            if self._on_folder_selected:
                self._on_folder_selected(path)
        elif os.path.isfile(path):
            self._show_selected_file(path)
            self._on_file_selected(path)

    def _on_drag_enter(self, _event: object) -> None:
        self.configure(border_color=("dodgerblue", "dodgerblue"))

    def _on_drag_leave(self, _event: object) -> None:
        self.configure(border_color=("gray70", "gray30"))

    # ── Browse fallbacks ─────────────────────────────────────────────

    def _browse_file(self) -> None:
        path = filedialog.askopenfilename(
            title=LocaleManager.get("file_dialog_title"),
        )
        if path:
            self._show_selected_file(path)
            self._on_file_selected(path)

    def _browse_folder(self) -> None:
        path = filedialog.askdirectory(
            title=LocaleManager.get("folder_dialog_title"),
        )
        if path:
            self._show_selected_folder(path)
            if self._on_folder_selected:
                self._on_folder_selected(path)

    # ── Visual helpers ───────────────────────────────────────────────

    def _show_selected_file(self, path: str) -> None:
        name = os.path.basename(path)
        self._selected_name = name
        self._is_folder = False
        self._text_label.configure(
            text=LocaleManager.get("drop_selected").format(name=name),
            text_color=("gray20", "gray80"),
        )
        self.configure(border_color=("green", "green"))

    def _show_selected_folder(self, path: str) -> None:
        name = os.path.basename(path) or path
        files = collect_files(path)
        self._selected_name = name
        self._is_folder = True
        self._folder_count = len(files)
        self._text_label.configure(
            text=LocaleManager.get("drop_selected_folder").format(
                name=name, count=len(files),
            ),
            text_color=("gray20", "gray80"),
        )
        self.configure(border_color=("green", "green"))

    def reset(self) -> None:
        self._selected_name = None
        self._is_folder = False
        self._folder_count = 0
        self._text_label.configure(
            text=self._hint_text(), text_color=("gray40", "gray60"),
        )
        self.configure(border_color=("gray70", "gray30"))
