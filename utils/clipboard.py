"""Clipboard utilities — cross-platform copy via tkinter."""

from __future__ import annotations

import tkinter as tk


def copy_to_clipboard(text: str, root: tk.Misc | None = None) -> None:
    """Copy *text* to the system clipboard.

    Uses the provided tkinter *root* widget (or creates a temporary hidden
    window if none is given) to access the clipboard.

    Args:
        text: The string to copy.
        root: An existing tkinter widget whose clipboard methods to use.
              Passing the app root avoids creating a temporary window.
    """
    if root is not None:
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
    else:
        # Fallback: spin up a throw-away Tk window.
        _tmp = tk.Tk()
        _tmp.withdraw()
        _tmp.clipboard_clear()
        _tmp.clipboard_append(text)
        _tmp.update()
        _tmp.destroy()
