"""Settings dialog — language selection."""

from __future__ import annotations

import customtkinter as ctk

from i18n.locale_manager import LocaleManager
from utils.config import load_config, save_config


class SettingsDialog(ctk.CTkToplevel):
    """Modal-like settings window with language selector."""

    def __init__(self, master: ctk.CTkBaseClass) -> None:
        super().__init__(master)
        self.title(LocaleManager.get("settings_title"))
        self.geometry("360x200")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        self._build()
        # Centre on parent
        self.after(10, self._center)

    def _build(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=20)

        # Language selector
        ctk.CTkLabel(
            container,
            text=LocaleManager.get("select_language"),
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", pady=(0, 8))

        supported = LocaleManager.supported()
        self._lang_names = list(supported.values())
        self._lang_codes = list(supported.keys())

        current_idx = (
            self._lang_codes.index(LocaleManager.current_lang())
            if LocaleManager.current_lang() in self._lang_codes
            else 0
        )

        self._lang_var = ctk.StringVar(value=self._lang_names[current_idx])
        self._lang_menu = ctk.CTkOptionMenu(
            container,
            variable=self._lang_var,
            values=self._lang_names,
            width=260,
        )
        self._lang_menu.pack(fill="x", pady=(0, 20))

        # Buttons
        btn_row = ctk.CTkFrame(container, fg_color="transparent")
        btn_row.pack(fill="x")

        ctk.CTkButton(
            btn_row,
            text=LocaleManager.get("apply"),
            width=120,
            command=self._apply,
        ).pack(side="left", expand=True, padx=(0, 6))

        ctk.CTkButton(
            btn_row,
            text=LocaleManager.get("cancel"),
            width=120,
            fg_color="gray40",
            hover_color="gray50",
            command=self.destroy,
        ).pack(side="right", expand=True, padx=(6, 0))

    def _apply(self) -> None:
        selected_name = self._lang_var.get()
        idx = self._lang_names.index(selected_name)
        code = self._lang_codes[idx]
        LocaleManager.set_language(code)
        cfg = load_config()
        cfg["language"] = code
        save_config(cfg)
        self.destroy()

    def _center(self) -> None:
        self.update_idletasks()
        pw = self.master.winfo_width()
        ph = self.master.winfo_height()
        px = self.master.winfo_x()
        py = self.master.winfo_y()
        w = self.winfo_width()
        h = self.winfo_height()
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"+{x}+{y}")
