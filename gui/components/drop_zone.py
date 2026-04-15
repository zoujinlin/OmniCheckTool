"""Drop-zone widget — drag-and-drop target and file-browser button.

The widget is a CTkFrame that registers itself as a DnD target when a
TkinterDnD-capable root window is available.  If TkinterDnD is absent (e.g.
during unit tests), the widget falls back gracefully to browse-only mode.
"""

from __future__ import annotations

import os
from typing import Callable, Optional

import customtkinter as ctk

try:
    import tkinterdnd2  # type: ignore[import]

    _DND_AVAILABLE = True
except ImportError:
    _DND_AVAILABLE = False


class DropZone(ctk.CTkFrame):
    """A styled frame that accepts file drops and/or manual browsing.

    Args:
        master: Parent widget.
        on_file_selected: Callback invoked with a file path string whenever
                          the user drops a file or picks one via the dialog.
        **kwargs: Forwarded to ``CTkFrame``.
    """

    # Visual tokens — kept here so they're easy to tweak.
    _IDLE_BORDER = "#4A90D9"
    _HOVER_BORDER = "#1F6EBF"
    _IDLE_BG_DARK = "#1E1E2E"
    _IDLE_BG_LIGHT = "#F0F4FA"

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_file_selected: Callable[[str], None],
        **kwargs: object,
    ) -> None:
        super().__init__(master, corner_radius=12, **kwargs)  # type: ignore[arg-type]
        self._on_file_selected = on_file_selected
        self._selected_path: Optional[str] = None

        self._build()
        self._register_dnd()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Inner container gives the illusion of a dashed border via padding.
        self._inner = ctk.CTkFrame(
            self,
            corner_radius=8,
            border_width=2,
            border_color=self._IDLE_BORDER,
        )
        self._inner.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        self._inner.grid_columnconfigure(0, weight=1)

        # Icon label
        self._icon_label = ctk.CTkLabel(
            self._inner,
            text="📂",
            font=ctk.CTkFont(size=40),
        )
        self._icon_label.grid(row=0, column=0, pady=(20, 4))

        # Primary instruction text
        self._hint_label = ctk.CTkLabel(
            self._inner,
            text="Drag & Drop a file here",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self._hint_label.grid(row=1, column=0, pady=(0, 4))

        # Sub-text
        self._sub_label = ctk.CTkLabel(
            self._inner,
            text="or",
            font=ctk.CTkFont(size=12),
            text_color="gray",
        )
        self._sub_label.grid(row=2, column=0)

        # Browse button
        self._browse_btn = ctk.CTkButton(
            self._inner,
            text="Browse File…",
            width=140,
            command=self._browse,
        )
        self._browse_btn.grid(row=3, column=0, pady=(6, 6))

        # Selected file label (shown after a file is chosen)
        self._file_label = ctk.CTkLabel(
            self._inner,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            wraplength=260,
        )
        self._file_label.grid(row=4, column=0, pady=(0, 14))

    # ------------------------------------------------------------------
    # Drag-and-drop registration
    # ------------------------------------------------------------------

    def _register_dnd(self) -> None:
        """Attach DnD bindings if tkinterdnd2 is available."""
        if not _DND_AVAILABLE:
            return
        try:
            self.drop_target_register(tkinterdnd2.DND_FILES)  # type: ignore[attr-defined]
            self.dnd_bind("<<DropEnter>>", self._on_dnd_enter)
            self.dnd_bind("<<DropLeave>>", self._on_dnd_leave)
            self.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            # Root window may not support DnD (e.g. plain tkinter.Tk).
            pass

    # ------------------------------------------------------------------
    # DnD event handlers
    # ------------------------------------------------------------------

    def _on_dnd_enter(self, event: object) -> None:
        """Highlight the zone when a drag enters."""
        self._inner.configure(border_color=self._HOVER_BORDER)

    def _on_dnd_leave(self, event: object) -> None:
        """Restore idle style when the drag leaves."""
        self._inner.configure(border_color=self._IDLE_BORDER)

    def _on_drop(self, event: object) -> None:
        """Handle a dropped file/folder."""
        self._inner.configure(border_color=self._IDLE_BORDER)
        raw: str = getattr(event, "data", "")
        from utils.validators import parse_drop_paths

        paths = parse_drop_paths(raw)
        if not paths:
            return

        # Use the first valid file path from the drop.
        for candidate in paths:
            if os.path.isfile(candidate):
                self._set_path(candidate)
                return

        # If none is a regular file, still accept whatever was dropped first.
        self._set_path(paths[0])

    # ------------------------------------------------------------------
    # Browse button
    # ------------------------------------------------------------------

    def _browse(self) -> None:
        from utils.file_dialog import ask_open_file

        path = ask_open_file()
        if path:
            self._set_path(path)

    # ------------------------------------------------------------------
    # Path management
    # ------------------------------------------------------------------

    def _set_path(self, path: str) -> None:
        self._selected_path = path
        name = os.path.basename(path)
        # Truncate very long names.
        display = name if len(name) <= 38 else name[:35] + "…"
        self._file_label.configure(text=display)
        self._on_file_selected(path)

    def clear(self) -> None:
        """Reset the drop zone to its initial state."""
        self._selected_path = None
        self._file_label.configure(text="")

    @property
    def selected_path(self) -> Optional[str]:
        """The currently selected file path, or ``None``."""
        return self._selected_path
