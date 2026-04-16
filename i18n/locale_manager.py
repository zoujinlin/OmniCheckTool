"""Locale manager — observable singleton that drives UI text updates.

Components register callbacks via ``on_change`` and receive the new locale
dict every time the language is switched.
"""

from __future__ import annotations

from typing import Callable

from i18n.locales import LOCALES, SUPPORTED_LANGUAGES

LocaleDict = dict[str, str]
Listener = Callable[[LocaleDict], None]


class LocaleManager:
    """Manages the active language and notifies listeners on change."""

    _current_lang: str = "en"
    _listeners: list[Listener] = []

    @classmethod
    def initialize(cls, lang: str = "en") -> None:
        cls._current_lang = lang if lang in LOCALES else "en"
        cls._listeners = []

    @classmethod
    def current_lang(cls) -> str:
        return cls._current_lang

    @classmethod
    def get(cls, key: str) -> str:
        """Return the translated string for *key* in the active locale."""
        return LOCALES.get(cls._current_lang, LOCALES["en"]).get(
            key, LOCALES["en"].get(key, key),
        )

    @classmethod
    def set_language(cls, lang: str) -> None:
        """Switch language and notify all registered listeners."""
        if lang not in LOCALES:
            return
        cls._current_lang = lang
        locale = LOCALES[lang]
        for listener in cls._listeners:
            listener(locale)

    @classmethod
    def on_change(cls, listener: Listener) -> None:
        """Register a callback invoked with the new locale dict on switch."""
        cls._listeners.append(listener)

    @classmethod
    def supported(cls) -> dict[str, str]:
        """Return ``{code: display_name}`` for all supported languages."""
        return dict(SUPPORTED_LANGUAGES)
