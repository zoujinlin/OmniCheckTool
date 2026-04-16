"""Controls panel — algorithm selector, expected-hash input, calculate button."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from i18n.locale_manager import LocaleManager


class ControlsPanel(ctk.CTkFrame):
    """Collects user inputs: algorithm choice, optional expected hash."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        algorithm_names: list[str],
        on_calculate: Callable[[], None],
        **kwargs: object,
    ) -> None:
        super().__init__(master, **kwargs)
        self._on_calculate = on_calculate
        self.configure(fg_color="transparent")
        self._build(algorithm_names)
        LocaleManager.on_change(lambda _l: self._refresh_locale())

    def _build(self, algorithm_names: list[str]) -> None:
        # ── Row 1: Algorithm dropdown ────────────────────────────────
        algo_row = ctk.CTkFrame(self, fg_color="transparent")
        algo_row.pack(fill="x", pady=(0, 8))

        self._algo_label = ctk.CTkLabel(
            algo_row,
            text=LocaleManager.get("algorithm"),
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self._algo_label.pack(side="left", padx=(0, 8))

        self._algo_var = ctk.StringVar(
            value=algorithm_names[0] if algorithm_names else "",
        )
        self._algo_menu = ctk.CTkOptionMenu(
            algo_row,
            variable=self._algo_var,
            values=algorithm_names,
            width=140,
        )
        self._algo_menu.pack(side="left")

        # ── Row 2: Expected hash ─────────────────────────────────────
        hash_row = ctk.CTkFrame(self, fg_color="transparent")
        hash_row.pack(fill="x", pady=(0, 8))

        self._hash_label = ctk.CTkLabel(
            hash_row,
            text=LocaleManager.get("expected_hash"),
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self._hash_label.pack(side="left", padx=(0, 8))

        self._expected_var = ctk.StringVar()
        self._expected_entry = ctk.CTkEntry(
            hash_row,
            textvariable=self._expected_var,
            placeholder_text=LocaleManager.get("expected_placeholder"),
        )
        self._expected_entry.pack(side="left", fill="x", expand=True)

        # ── Row 3: Calculate button ──────────────────────────────────
        self._calc_btn = ctk.CTkButton(
            self,
            text=LocaleManager.get("calculate"),
            font=ctk.CTkFont(size=14, weight="bold"),
            height=38,
            command=self._on_calculate,
        )
        self._calc_btn.pack(fill="x", pady=(4, 0))

    def _refresh_locale(self) -> None:
        self._algo_label.configure(text=LocaleManager.get("algorithm"))
        self._hash_label.configure(text=LocaleManager.get("expected_hash"))
        self._expected_entry.configure(
            placeholder_text=LocaleManager.get("expected_placeholder"),
        )
        self._calc_btn.configure(text=LocaleManager.get("calculate"))

    # ── Public API ───────────────────────────────────────────────────

    @property
    def selected_algorithm(self) -> str:
        return self._algo_var.get()

    @property
    def expected_hash(self) -> str:
        return self._expected_var.get().strip()

    def set_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self._calc_btn.configure(state=state)
        self._algo_menu.configure(state=state)
        self._expected_entry.configure(state=state)
