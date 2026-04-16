"""Help dialog — embedded usage guide with language-aware content."""

from __future__ import annotations

import customtkinter as ctk

from i18n.help_content import HELP_CONTENT
from i18n.locale_manager import LocaleManager


class HelpDialog(ctk.CTkToplevel):
    """Read-only text window showing the usage guide in the active language."""

    def __init__(self, master: ctk.CTkBaseClass) -> None:
        super().__init__(master)
        self.title(LocaleManager.get("help_title"))
        self.geometry("580x540")
        self.minsize(460, 400)
        self.transient(master)

        self._build()
        self.after(10, self._center)

    def _build(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        self._textbox = ctk.CTkTextbox(
            container,
            font=ctk.CTkFont(family="Consolas", size=13),
            wrap="word",
            corner_radius=8,
        )
        self._textbox.pack(fill="both", expand=True, pady=(0, 12))

        lang = LocaleManager.current_lang()
        content = HELP_CONTENT.get(lang, HELP_CONTENT.get("en", ""))
        self._textbox.insert("1.0", content)
        self._textbox.configure(state="disabled")  # read-only

        ctk.CTkButton(
            container,
            text=LocaleManager.get("close"),
            width=120,
            command=self.destroy,
        ).pack()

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
