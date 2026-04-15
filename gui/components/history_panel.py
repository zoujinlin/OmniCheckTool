"""History panel — scrollable list of completed verifications."""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field
from typing import Optional

import customtkinter as ctk


@dataclass
class HistoryEntry:
    """A single verification record."""

    file_name: str
    algorithm: str
    hash_value: str
    matched: Optional[bool]  # True=match, False=mismatch, None=no comparison
    timestamp: datetime.datetime = field(default_factory=datetime.datetime.now)

    @property
    def status_icon(self) -> str:
        if self.matched is True:
            return "✅"
        if self.matched is False:
            return "❌"
        return "—"

    @property
    def time_str(self) -> str:
        return self.timestamp.strftime("%H:%M:%S")

    @property
    def short_hash(self) -> str:
        if len(self.hash_value) > 16:
            return self.hash_value[:14] + "…"
        return self.hash_value


class HistoryPanel(ctk.CTkFrame):
    """Scrollable history list showing recent verifications.

    Args:
        master: Parent widget.
    """

    # Column widths (pixels) and header labels
    _COLUMNS = [
        ("File", 200),
        ("Algorithm", 80),
        ("Hash", 150),
        ("Status", 70),
        ("Time", 80),
    ]

    _ROW_HEIGHT = 32

    def __init__(self, master: ctk.CTkBaseClass, **kwargs: object) -> None:
        super().__init__(master, corner_radius=12, **kwargs)  # type: ignore[arg-type]
        self._entries: list[HistoryEntry] = []
        self._row_frames: list[ctk.CTkFrame] = []
        self._build()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        # ── Header bar ─────────────────────────────────────────────────
        header_bar = ctk.CTkFrame(self, fg_color="transparent")
        header_bar.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))

        ctk.CTkLabel(
            header_bar,
            text="History",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).pack(side="left")

        self._clear_btn = ctk.CTkButton(
            header_bar,
            text="Clear History",
            width=110,
            fg_color="transparent",
            border_width=1,
            command=self.clear,
        )
        self._clear_btn.pack(side="right")

        # ── Column headers ─────────────────────────────────────────────
        col_header = ctk.CTkFrame(self, fg_color="transparent")
        col_header.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 2))

        for col_name, col_width in self._COLUMNS:
            ctk.CTkLabel(
                col_header,
                text=col_name,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="gray",
                width=col_width,
                anchor="w",
            ).pack(side="left", padx=(0, 4))

        # Thin separator
        sep = ctk.CTkFrame(self, height=1, fg_color="gray70")
        sep.grid(row=2, column=0, sticky="ew", padx=12)

        # ── Scrollable list ────────────────────────────────────────────
        self._scroll_frame = ctk.CTkScrollableFrame(
            self,
            height=150,
            fg_color="transparent",
        )
        self._scroll_frame.grid(row=3, column=0, sticky="nsew", padx=12, pady=(4, 10))
        self._scroll_frame.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Empty-state label
        self._empty_label = ctk.CTkLabel(
            self._scroll_frame,
            text="No verifications yet.",
            text_color="gray",
            font=ctk.CTkFont(size=12),
        )
        self._empty_label.pack(pady=20)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add_entry(self, entry: HistoryEntry) -> None:
        """Prepend *entry* to the history list (newest first)."""
        self._entries.insert(0, entry)
        self._rebuild_rows()

    def clear(self) -> None:
        """Remove all history entries."""
        self._entries.clear()
        self._rebuild_rows()

    # ------------------------------------------------------------------
    # Internal rendering
    # ------------------------------------------------------------------

    def _rebuild_rows(self) -> None:
        """Destroy and recreate all row widgets from current ``_entries``."""
        # Clear existing row frames.
        for frame in self._row_frames:
            frame.destroy()
        self._row_frames.clear()

        # Empty state
        if not self._entries:
            self._empty_label.pack(pady=20)
            return

        self._empty_label.pack_forget()

        for idx, entry in enumerate(self._entries):
            # Alternate row background for readability.
            bg = "transparent"
            row_frame = ctk.CTkFrame(
                self._scroll_frame,
                fg_color=bg,
                corner_radius=4,
                height=self._ROW_HEIGHT,
            )
            row_frame.pack(fill="x", pady=1)

            # File name
            ctk.CTkLabel(
                row_frame,
                text=self._truncate(entry.file_name, 28),
                font=ctk.CTkFont(size=11),
                width=self._COLUMNS[0][1],
                anchor="w",
            ).pack(side="left", padx=(4, 4))

            # Algorithm
            ctk.CTkLabel(
                row_frame,
                text=entry.algorithm,
                font=ctk.CTkFont(size=11),
                width=self._COLUMNS[1][1],
                anchor="w",
            ).pack(side="left", padx=(0, 4))

            # Short hash
            ctk.CTkLabel(
                row_frame,
                text=entry.short_hash,
                font=ctk.CTkFont(family="Courier", size=11),
                width=self._COLUMNS[2][1],
                anchor="w",
            ).pack(side="left", padx=(0, 4))

            # Status icon
            colour = (
                "#2DC653"
                if entry.matched is True
                else "#E53935"
                if entry.matched is False
                else "gray"
            )
            ctk.CTkLabel(
                row_frame,
                text=entry.status_icon,
                font=ctk.CTkFont(size=13),
                text_color=colour,
                width=self._COLUMNS[3][1],
                anchor="center",
            ).pack(side="left", padx=(0, 4))

            # Timestamp
            ctk.CTkLabel(
                row_frame,
                text=entry.time_str,
                font=ctk.CTkFont(size=11),
                text_color="gray",
                width=self._COLUMNS[4][1],
                anchor="w",
            ).pack(side="left", padx=(0, 4))

            self._row_frames.append(row_frame)

    @staticmethod
    def _truncate(text: str, max_len: int) -> str:
        return text if len(text) <= max_len else text[: max_len - 1] + "…"
