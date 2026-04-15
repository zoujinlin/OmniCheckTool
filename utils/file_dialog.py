"""File dialog utilities."""

from __future__ import annotations

import tkinter.filedialog as fd
from typing import Optional


def ask_open_file(
    title: str = "Select file to verify",
    filetypes: tuple[tuple[str, str], ...] = (("All files", "*.*"),),
) -> Optional[str]:
    """Open a native file-picker dialog and return the chosen path.

    Returns:
        Absolute path string, or ``None`` if the user cancelled.
    """
    path = fd.askopenfilename(title=title, filetypes=filetypes)
    return path if path else None
