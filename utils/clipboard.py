"""Clipboard helper — uses the Tk clipboard under the hood."""

from __future__ import annotations

import tkinter as tk


def copy_to_clipboard(widget: tk.Misc, text: str) -> None:
    """Copy *text* to the system clipboard via the Tk widget tree."""
    widget.clipboard_clear()
    widget.clipboard_append(text)
