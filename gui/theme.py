"""Theme management — Light / Dark mode toggle powered by CustomTkinter."""

from __future__ import annotations

import customtkinter as ctk


class ThemeManager:
    """Singleton-style manager for the application colour theme."""

    _current: str = "dark"

    @classmethod
    def toggle(cls) -> str:
        """Switch between light and dark mode; return the new mode name."""
        cls._current = "light" if cls._current == "dark" else "dark"
        ctk.set_appearance_mode(cls._current)
        return cls._current

    @classmethod
    def current(cls) -> str:
        return cls._current

    @classmethod
    def initialize(cls) -> None:
        """Apply the default theme.  Call once before creating the root window."""
        ctk.set_appearance_mode(cls._current)
        ctk.set_default_color_theme("blue")
