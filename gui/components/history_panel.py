"""History panel — scrollable list of past verifications."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import customtkinter as ctk

from i18n.locale_manager import LocaleManager


@dataclass
class HistoryEntry:
    """One completed (or failed) verification record."""

    filename: str
    algorithm: str
    hash_value: str
    status: str  # "match" | "mismatch" | "done" | "error"
    timestamp: datetime


# Status icon / colour mapping
_STATUS_STYLE: dict[str, tuple[str, str]] = {
    "match": ("\u2705", "green"),
    "mismatch": ("\u274C", "red"),
    "done": ("\u2705", "green"),
    "error": ("\u26A0\uFE0F", "orange"),
}


class HistoryPanel(ctk.CTkFrame):
    """Displays a scrollable log of recent hash verifications."""

    def __init__(self, master: ctk.CTkBaseClass, **kwargs: object) -> None:
        super().__init__(master, **kwargs)
        self._entries: list[HistoryEntry] = []
        self._build()
        LocaleManager.on_change(lambda _l: self._refresh_locale())

    def _build(self) -> None:
        self.configure(corner_radius=10)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(10, 4))

        self._header_label = ctk.CTkLabel(
            header, text=LocaleManager.get("history"),
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self._header_label.pack(side="left")

        self._clear_btn = ctk.CTkButton(
            header, text=LocaleManager.get("clear"), width=80, command=self.clear,
        )
        self._clear_btn.pack(side="right")

        # Scrollable list
        self._scroll = ctk.CTkScrollableFrame(self, height=160, corner_radius=6)
        self._scroll.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        self._placeholder = ctk.CTkLabel(
            self._scroll,
            text=LocaleManager.get("no_history"),
            text_color=("gray50", "gray50"),
            font=ctk.CTkFont(size=12),
        )
        self._placeholder.pack(pady=20)

    def _refresh_locale(self) -> None:
        self._header_label.configure(text=LocaleManager.get("history"))
        self._clear_btn.configure(text=LocaleManager.get("clear"))
        if self._placeholder is not None and self._placeholder.winfo_exists():
            self._placeholder.configure(text=LocaleManager.get("no_history"))

    # ── Public API ───────────────────────────────────────────────────

    def add_entry(self, entry: HistoryEntry) -> None:
        """Prepend a new entry to the top of the history list."""
        self._entries.insert(0, entry)

        # Remove placeholder on first real entry
        if self._placeholder is not None and self._placeholder.winfo_exists():
            self._placeholder.destroy()
            self._placeholder = None  # type: ignore[assignment]

        self._render_row(entry, at_top=True)

    def clear(self) -> None:
        """Remove all entries and restore the placeholder."""
        self._entries.clear()
        for w in self._scroll.winfo_children():
            w.destroy()

        self._placeholder = ctk.CTkLabel(
            self._scroll,
            text=LocaleManager.get("no_history"),
            text_color=("gray50", "gray50"),
            font=ctk.CTkFont(size=12),
        )
        self._placeholder.pack(pady=20)

    # ── Rendering ────────────────────────────────────────────────────

    def _render_row(self, entry: HistoryEntry, *, at_top: bool = False) -> None:
        icon, _colour = _STATUS_STYLE.get(entry.status, ("\u2754", "gray"))

        # Capture the current first child BEFORE creating the new row,
        # otherwise winfo_children() will include the new (unpacked) row.
        insert_before = self._first_row_widget() if at_top else None

        row = ctk.CTkFrame(self._scroll, corner_radius=6, height=36)
        if insert_before is not None:
            row.pack(fill="x", pady=2, before=insert_before)
        else:
            row.pack(fill="x", pady=2)
        row.pack_propagate(False)

        # Status icon
        ctk.CTkLabel(
            row, text=icon, width=28, font=ctk.CTkFont(size=13),
        ).pack(side="left", padx=(8, 4))

        # File name (truncated)
        name = entry.filename
        if len(name) > 25:
            name = name[:22] + "\u2026"
        ctk.CTkLabel(
            row,
            text=name,
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
            width=180,
        ).pack(side="left", padx=(0, 4))

        # Algorithm badge
        ctk.CTkLabel(
            row, text=entry.algorithm, font=ctk.CTkFont(size=11), width=50,
        ).pack(side="left", padx=(0, 4))

        # Hash (abbreviated)
        short = (
            entry.hash_value[:16] + "\u2026"
            if len(entry.hash_value) > 16
            else entry.hash_value
        )
        ctk.CTkLabel(
            row,
            text=short,
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color=("gray30", "gray70"),
            anchor="w",
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))

        # Timestamp
        ctk.CTkLabel(
            row,
            text=entry.timestamp.strftime("%H:%M:%S"),
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray50"),
        ).pack(side="right", padx=(0, 8))

    def _first_row_widget(self) -> ctk.CTkFrame | None:
        """Return the topmost row widget so new rows can be inserted before it."""
        children = self._scroll.winfo_children()
        return children[0] if children else None
