"""lockguardium_login.py
----------------------------------------------------
Standalone login gate for **LockGuardium** – *ttkbootstrap* edition.
This variant is **not wired** to the main application; it simply shows
an animated "Welcome, back!" headline and a master‑password prompt.

Features
~~~~~~~~
• Dark theme *darkly* + neon‑green accent (#17C964) to match the app.
• Typing animation: the "Welcome, back!" text is typed letter‑by‑letter,
  erased, then retyped in an infinite loop (`after()` callbacks).
• Password field (obscured) & Unlock button; no real validation logic
  yet – replace the stub as needed.

Run standalone
--------------
```bash
pip install ttkbootstrap
python lockguardium_login.py
```
"""
from __future__ import annotations

import itertools
import sys
from tkinter import StringVar

import ttkbootstrap as tb
from ttkbootstrap.constants import *

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
ACCENT = "#17C964"
WELCOME_MSG = "Welcome, back!"
TYPE_DELAY_MS = 85      # delay between letters
PAUSE_MS = 1200         # pause before erase / restart


class LoginWindow(tb.Window):
    """Login window with looping typing animation."""

    def __init__(self) -> None:
        super().__init__(themename="darkly")
        self.title("LockGuardium – Login")
        self.geometry("560x340")
        self.resizable(False, False)
        self.eval("tk::PlaceWindow . center")  # centre on screen

        # state for typing animation
        self._cursor = itertools.cycle(range(len(WELCOME_MSG) + 1))

        self.password_var = StringVar()
        self._build_ui()
        self._animate_typing()  # kick‑off animation

    # ------------------------------------------------------------------
    # UI helpers
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        style = self.style
        style.configure(
            "Accent.TLabel",
            foreground=ACCENT,
            font=("Inter", 48, "bold"),
        )
        style.configure("SmallAccent.TLabel", foreground=ACCENT, font=("Inter", 16, "bold"))

        container = tb.Frame(self, padding=40, bootstyle=SECONDARY)  # BG_ELEVATION
        container.pack(fill=BOTH, expand=True)

        # Animated headline
        self.welcome_lbl = tb.Label(container, text="", style="Accent.TLabel")
        self.welcome_lbl.pack(pady=(0, 30))

        # Password entry
        entry = tb.Entry(
            container,
            textvariable=self.password_var,
            show="•",
            font=("Inter", 12),
            width=32,
            bootstyle=DARK,
        )
        entry.pack(pady=(0, 15))
        entry.focus_set()

        # Unlock button – stub functionality
        unlock_btn = tb.Button(
            container,
            text="Unlock",
            width=18,
            bootstyle=(SUCCESS, OUTLINE),
            command=self._on_unlock,
        )
        unlock_btn.pack()

        # Info label
        self.info_lbl = tb.Label(container, text="", style="SmallAccent.TLabel")
        self.info_lbl.pack(pady=(15, 0))

        # bind <Return> key
        self.bind("<Return>", lambda _e: self._on_unlock())

    # ------------------------------------------------------------------
    # Typing animation
    # ------------------------------------------------------------------
    def _animate_typing(self) -> None:
        idx = next(self._cursor)
        self.welcome_lbl.configure(text=WELCOME_MSG[:idx])

        # restart the iterator once full sentence is shown & paused
        if idx == len(WELCOME_MSG):
            # create a reverse iterator to simulate erase effect
            self.after(PAUSE_MS, self._start_reverse_erase)
        else:
            self.after(TYPE_DELAY_MS, self._animate_typing)

    def _start_reverse_erase(self) -> None:
        for i in range(len(WELCOME_MSG) - 1, -1, -1):
            self.after(TYPE_DELAY_MS * (len(WELCOME_MSG) - i), lambda n=i: self.welcome_lbl.configure(text=WELCOME_MSG[:n]))
        # after erase schedule fresh typing loop
        total_erase_time = TYPE_DELAY_MS * len(WELCOME_MSG)
        self.after(total_erase_time + TYPE_DELAY_MS, self._reset_cursor)

    def _reset_cursor(self) -> None:
        self._cursor = itertools.cycle(range(len(WELCOME_MSG) + 1))
        self._animate_typing()

    # ------------------------------------------------------------------
    # Stub business logic
    # ------------------------------------------------------------------
    def _on_unlock(self) -> None:
        # This is just a stub – replace with real validation logic
        self.info_lbl.configure(text="(Login functionality not implemented)")
        self.password_var.set("")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    LoginWindow().mainloop()