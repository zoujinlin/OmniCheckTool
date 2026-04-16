"""Result panel — displays hash results in a scrollable table.

Supports both single-file and multi-file (folder) results.  Each row shows
the file name, full hash value, and a per-row copy button.  Hash values are
rendered in a selectable entry so users can select / copy any substring.
"""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from i18n.locale_manager import LocaleManager


class ResultPanel(ctk.CTkFrame):
    """Shows hash results with full values and copy support."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_copy: Callable[[str], None],
        **kwargs: object,
    ) -> None:
        super().__init__(master, **kwargs)
        self._on_copy = on_copy
        self._results: list[dict] = []  # [{filename, hash, status}]
        self._current_hash: str = ""
        self._row_widgets: list[ctk.CTkFrame] = []
        self._build()
        LocaleManager.on_change(lambda _l: self._refresh_locale())

    def _build(self) -> None:
        self.configure(corner_radius=10)

        # ── Header row ───────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(10, 4))

        self._result_label = ctk.CTkLabel(
            header, text=LocaleManager.get("result"),
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self._result_label.pack(side="left")

        self._status_label = ctk.CTkLabel(
            header, text="", font=ctk.CTkFont(size=13),
        )
        self._status_label.pack(side="right")

        # ── Scrollable results area ──────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(self, height=120, corner_radius=6)
        self._scroll.pack(fill="both", expand=True, padx=12, pady=(0, 4))

        # Configure grid columns for the scroll frame
        self._scroll.columnconfigure(1, weight=1)

        self._placeholder = ctk.CTkLabel(
            self._scroll,
            text=LocaleManager.get("no_result"),
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color=("gray50", "gray50"),
        )
        self._placeholder.grid(row=0, column=0, columnspan=3, pady=10)

        # ── Bottom bar: progress + copy all ──────────────────────────
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=12, pady=(0, 10))

        self._progress = ctk.CTkProgressBar(bottom, height=8)
        self._progress.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self._progress.set(0)

        self._copy_all_btn = ctk.CTkButton(
            bottom, text=LocaleManager.get("copy_all"),
            width=80, command=self._do_copy_all,
        )
        self._copy_all_btn.pack(side="right")

    def _refresh_locale(self) -> None:
        self._result_label.configure(text=LocaleManager.get("result"))
        self._copy_all_btn.configure(text=LocaleManager.get("copy_all"))
        if self._placeholder is not None and self._placeholder.winfo_exists():
            self._placeholder.configure(text=LocaleManager.get("no_result"))

    # ── State transitions ────────────────────────────────────────────

    def set_progress(self, value: int) -> None:
        self._progress.set(value / 100.0)

    def set_calculating(self) -> None:
        self._clear_rows()
        self._status_label.configure(
            text=LocaleManager.get("status_calculating"),
            text_color=("gray40", "gray60"),
        )
        self._progress.set(0)
        self._current_hash = ""
        self._results.clear()

    def set_batch_progress(self, current: int, total: int) -> None:
        """Update status for multi-file batch processing."""
        self._status_label.configure(
            text=LocaleManager.get("batch_progress").format(
                current=current, total=total,
            ),
            text_color=("gray40", "gray60"),
        )
        self._progress.set(current / total if total else 0)

    def add_file_result(
        self, filename: str, hash_value: str, status: str = "done",
    ) -> None:
        """Add one file result row to the scrollable area."""
        # Hide placeholder
        if self._placeholder is not None and self._placeholder.winfo_exists():
            self._placeholder.grid_forget()

        self._results.append({
            "filename": filename, "hash": hash_value, "status": status,
        })
        self._current_hash = hash_value
        self._render_result_row(filename, hash_value, status)

    def set_result(self, hash_value: str, expected: str = "") -> None:
        """Single-file result (backward compat)."""
        self._clear_rows()
        self._current_hash = hash_value
        self._progress.set(1.0)

        status = "done"
        if expected:
            if hash_value.lower() == expected.lower():
                status = "match"
            else:
                status = "mismatch"

        self._results = [{"filename": "", "hash": hash_value, "status": status}]
        self._render_result_row("", hash_value, status)
        self._update_status(status)

    def set_batch_done(self, done: int, total: int) -> None:
        """Show final batch status."""
        self._status_label.configure(
            text=LocaleManager.get("batch_done").format(done=done, total=total),
            text_color="green",
        )
        self._progress.set(1.0)

    def set_error(self, message: str) -> None:
        self._clear_rows()
        self._status_label.configure(
            text=LocaleManager.get("status_error"), text_color="orange",
        )

        # Show error in a single row
        row_idx = 0
        row = ctk.CTkFrame(self._scroll, fg_color="transparent")
        row.grid(row=row_idx, column=0, columnspan=3, sticky="ew", pady=1)
        ctk.CTkLabel(
            row, text=message,
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color="orange", anchor="w",
        ).pack(side="left", fill="x", expand=True)
        self._row_widgets.append(row)

        self._progress.set(0)
        self._current_hash = ""

    def reset(self) -> None:
        self._clear_rows()
        self._status_label.configure(text="")
        self._progress.set(0)
        self._current_hash = ""
        self._results.clear()
        # Re-show placeholder
        self._placeholder = ctk.CTkLabel(
            self._scroll,
            text=LocaleManager.get("no_result"),
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color=("gray50", "gray50"),
        )
        self._placeholder.grid(row=0, column=0, columnspan=3, pady=10)

    # ── Internal rendering ───────────────────────────────────────────

    def _render_result_row(
        self, filename: str, hash_value: str, status: str,
    ) -> None:
        row_idx = len(self._row_widgets)
        row = ctk.CTkFrame(self._scroll, fg_color="transparent", height=30)
        row.grid(row=row_idx, column=0, columnspan=3, sticky="ew", pady=1)
        self._scroll.columnconfigure(0, weight=1)

        # Status icon
        icons = {
            "match": ("\u2705", "green"),
            "mismatch": ("\u274C", "red"),
            "done": ("\u2705", "green"),
            "error": ("\u26A0\uFE0F", "orange"),
        }
        icon, color = icons.get(status, ("\u2705", "green"))

        ctk.CTkLabel(
            row, text=icon, width=24, font=ctk.CTkFont(size=12),
        ).pack(side="left", padx=(0, 4))

        # Filename (if present, for batch mode)
        if filename:
            name = filename
            if len(name) > 30:
                name = name[:27] + "\u2026"
            ctk.CTkLabel(
                row, text=name,
                font=ctk.CTkFont(size=11, weight="bold"),
                anchor="w", width=200,
            ).pack(side="left", padx=(0, 6))

        # Hash value in a read-only entry (selectable + copyable)
        hash_entry = ctk.CTkEntry(
            row,
            font=ctk.CTkFont(family="Consolas", size=11),
            height=26,
            border_width=0,
            fg_color="transparent",
        )
        hash_entry.pack(side="left", fill="x", expand=True, padx=(0, 4))
        hash_entry.insert(0, hash_value)
        hash_entry.configure(state="readonly")

        # Copy button per row
        _hash = hash_value  # closure capture
        copy_btn = ctk.CTkButton(
            row, text="\U0001F4CB", width=30, height=24,
            command=lambda h=_hash: self._on_copy(h),
        )
        copy_btn.pack(side="right", padx=(0, 2))

        self._row_widgets.append(row)

    def _clear_rows(self) -> None:
        for w in self._row_widgets:
            w.destroy()
        self._row_widgets.clear()
        if self._placeholder is not None and self._placeholder.winfo_exists():
            self._placeholder.grid_forget()

    def _update_status(self, status: str) -> None:
        labels = {
            "match": (LocaleManager.get("status_match"), "green"),
            "mismatch": (LocaleManager.get("status_mismatch"), "red"),
            "done": (LocaleManager.get("status_done"), "green"),
            "error": (LocaleManager.get("status_error"), "orange"),
        }
        text, color = labels.get(status, (LocaleManager.get("status_done"), "green"))
        self._status_label.configure(text=text, text_color=color)

    def _do_copy_all(self) -> None:
        """Copy all results as text lines."""
        if not self._results:
            return
        lines = []
        for r in self._results:
            if r["filename"]:
                lines.append(f"{r['filename']}  {r['hash']}")
            else:
                lines.append(r["hash"])
        self._on_copy("\n".join(lines))
