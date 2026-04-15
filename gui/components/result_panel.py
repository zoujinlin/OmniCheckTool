"""Result panel — displays hash output, progress bar, and match status."""

from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk


class ResultPanel(ctk.CTkFrame):
    """Shows the computed hash, progress, and verification status.

    Args:
        master: Parent widget.
        on_copy: Callback invoked when the user clicks "Copy to Clipboard".
    """

    # Status display strings
    STATUS_IDLE = "—"
    STATUS_CALCULATING = "⏳  Calculating…"
    STATUS_MATCH = "✅  Hash Matches"
    STATUS_MISMATCH = "❌  Hash Mismatch"
    STATUS_NO_EXPECTED = "ℹ️  Computed (no expected hash provided)"

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_copy: Optional[Callable[[str], None]] = None,
        **kwargs: object,
    ) -> None:
        super().__init__(master, corner_radius=12, **kwargs)  # type: ignore[arg-type]
        self._on_copy = on_copy
        self._hash_value: str = ""
        self._build()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        # Section title
        title = ctk.CTkLabel(
            self,
            text="Result",
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w", padx=16, pady=(14, 4))

        # Hash value display (selectable textbox)
        self._hash_box = ctk.CTkTextbox(
            self,
            height=60,
            font=ctk.CTkFont(family="Courier", size=12),
            activate_scrollbars=False,
            wrap="char",
            state="disabled",
        )
        self._hash_box.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))

        # Progress bar
        self._progress_bar = ctk.CTkProgressBar(self, mode="determinate")
        self._progress_bar.set(0)
        self._progress_bar.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 4))

        # Progress percentage label
        self._progress_label = ctk.CTkLabel(
            self,
            text="0 %",
            font=ctk.CTkFont(size=11),
            text_color="gray",
        )
        self._progress_label.grid(row=3, column=0, sticky="e", padx=16, pady=(0, 8))

        # Status label
        self._status_label = ctk.CTkLabel(
            self,
            text=self.STATUS_IDLE,
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self._status_label.grid(row=4, column=0, pady=(0, 10))

        # Copy button
        self._copy_btn = ctk.CTkButton(
            self,
            text="Copy to Clipboard",
            width=180,
            state="disabled",
            command=self._handle_copy,
        )
        self._copy_btn.grid(row=5, column=0, pady=(0, 14))

    # ------------------------------------------------------------------
    # Public update API (called from the main App, safely from main thread)
    # ------------------------------------------------------------------

    def set_calculating(self) -> None:
        """Switch UI to calculating state."""
        self._hash_value = ""
        self._set_hash_text("")
        self._progress_bar.set(0)
        self._progress_label.configure(text="0 %")
        self._status_label.configure(text=self.STATUS_CALCULATING, text_color="#F0A500")
        self._copy_btn.configure(state="disabled")

    def update_progress(self, percent: int) -> None:
        """Update the progress bar to *percent* (0–100)."""
        value = max(0, min(100, percent)) / 100.0
        self._progress_bar.set(value)
        self._progress_label.configure(text=f"{percent} %")

    def set_result(
        self,
        hash_value: str,
        expected: Optional[str] = None,
    ) -> None:
        """Display *hash_value* and show match status vs *expected*.

        Args:
            hash_value: The computed hex digest.
            expected: The user-supplied expected hash, or ``None``/empty to
                      skip comparison.
        """
        self._hash_value = hash_value
        self._set_hash_text(hash_value)
        self._progress_bar.set(1.0)
        self._progress_label.configure(text="100 %")
        self._copy_btn.configure(state="normal")

        if expected and expected.strip():
            from utils.validators import normalise_hash

            if normalise_hash(hash_value) == normalise_hash(expected):
                self._status_label.configure(
                    text=self.STATUS_MATCH, text_color="#2DC653"
                )
            else:
                self._status_label.configure(
                    text=self.STATUS_MISMATCH, text_color="#E53935"
                )
        else:
            self._status_label.configure(
                text=self.STATUS_NO_EXPECTED, text_color="gray"
            )

    def set_error(self, message: str) -> None:
        """Show *message* as an error status."""
        self._set_hash_text("")
        self._progress_bar.set(0)
        self._progress_label.configure(text="0 %")
        self._status_label.configure(
            text=f"⚠️  {message}", text_color="#E53935"
        )
        self._copy_btn.configure(state="disabled")

    def reset(self) -> None:
        """Reset panel to initial idle state."""
        self._hash_value = ""
        self._set_hash_text("")
        self._progress_bar.set(0)
        self._progress_label.configure(text="0 %")
        self._status_label.configure(text=self.STATUS_IDLE, text_color="gray")
        self._copy_btn.configure(state="disabled")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _set_hash_text(self, text: str) -> None:
        self._hash_box.configure(state="normal")
        self._hash_box.delete("1.0", "end")
        if text:
            self._hash_box.insert("1.0", text)
        self._hash_box.configure(state="disabled")

    def _handle_copy(self) -> None:
        if self._on_copy and self._hash_value:
            self._on_copy(self._hash_value)

    def set_copy_button_text(self, text: str) -> None:
        """Update the label on the Copy to Clipboard button."""
        self._copy_btn.configure(text=text)

    @property
    def hash_value(self) -> str:
        """The last computed hash string, empty if none yet."""
        return self._hash_value
