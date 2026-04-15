"""Theme management — wraps CustomTkinter appearance API."""

from __future__ import annotations

import customtkinter as ctk


class ThemeManager:
    """Toggles between dark and light appearance modes.

    CustomTkinter stores the current mode globally, so a single instance
    suffices for the entire application.
    """

    MODES: tuple[str, str] = ("Dark", "Light")

    def __init__(self, initial_mode: str = "System") -> None:
        ctk.set_appearance_mode(initial_mode)
        ctk.set_default_color_theme("blue")
        # Resolve "System" to an explicit mode for toggle logic.
        resolved = ctk.get_appearance_mode()  # "Dark" or "Light"
        self._current: str = resolved if resolved in self.MODES else "Light"

    @property
    def current_mode(self) -> str:
        """The currently active appearance mode (``'Dark'`` or ``'Light'``)."""
        return self._current

    def toggle(self) -> str:
        """Switch to the opposite mode and return the new mode name."""
        self._current = "Light" if self._current == "Dark" else "Dark"
        ctk.set_appearance_mode(self._current)
        return self._current

    def set_mode(self, mode: str) -> None:
        """Explicitly set *mode* (``'Dark'`` or ``'Light'``)."""
        if mode not in self.MODES:
            raise ValueError(f"mode must be one of {self.MODES}, got {mode!r}")
        self._current = mode
        ctk.set_appearance_mode(mode)
