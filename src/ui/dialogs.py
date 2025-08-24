"""lockguardium_login.py
----------------------------------------------------
A minimal *ttkbootstrap* login gate for LockGuardium.
It asks the user for their **Master Password** before
launching the main dashboard window.

❱❱ How it works
----------------
1. `LoginWindow` is a standalone ttkbootstrap `Window`.
2. After successful verification (`verify_password`)
   the window is destroyed and `LockGuardiumApp`
   (imported from *lockguardium_ui_ttk.py*) is launched.
3. Password validation is a stub – replace the constant
   `MASTER_HASH` with your own stored hash + a secure
   comparison routine (e.g. `argon2` or `bcrypt`).

Run standalone: `python lockguardium_login.py`

Dependencies
------------
```
pip install ttkbootstrap argon2-cffi
```
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from tkinter import StringVar

import ttkbootstrap as tb
from ttkbootstrap.constants import *

# --- Import the main application ---------------------------
APP_ROOT = Path(__file__).resolve().parent
sys.path.append(str(APP_ROOT))  # ensures local import works
from app import LockGuardiumApp  # noqa: E402

# ---------------------------------------------------------------------------
# Configuration – REPLACE WITH YOUR OWN STORAGE / HASH METHOD
# ---------------------------------------------------------------------------
# For demo purposes we hash the literal string "password" with SHA‑256.
# In production store a salted Argon2id hash outside the source tree!
MASTER_HASH = hashlib.sha256(b"password").hexdigest()


class LoginWindow(tb.Window):
    """A small centred window asking for the master password."""

    def __init__(self) -> None:
        super().__init__(themename="darkly")
        self.title("LockGuardium – Unlock Vault")
        self.geometry("420x220")
        self.resizable(False, False)

        self.password_var = StringVar()
        self._build_ui()

    # ------------------------------------------------------------------
    # UI helpers
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        style = self.style
        ACCENT = "#17C964"
        style.configure("Accent.TLabel", foreground=ACCENT, font=("Inter", 20, "bold"))
        style.configure("Error.TLabel", foreground="#F75F5F")

        container = tb.Frame(self, padding=30, bootstyle=SECONDARY)  # BG_ELEVATION
        container.pack(fill=BOTH, expand=True)

        # Logo / title
        tb.Label(container, text="LockGuardium", style="Accent.TLabel").pack(pady=(0, 10))

        # Password Entry
        entry = tb.Entry(
            container,
            textvariable=self.password_var,
            show="•",
            font=("Inter", 12),
            width=32,
            bootstyle=DARK,
        )
        entry.pack(pady=5)
        entry.focus_set()

        # Unlock button
        unlock_btn = tb.Button(
            container,
            text="Unlock",
            width=18,
            bootstyle=(SUCCESS, OUTLINE),
            command=self._on_unlock,
        )
        unlock_btn.pack(pady=15)

        # Error label placeholder
        self.error_lbl = tb.Label(container, text="", style="Error.TLabel")
        self.error_lbl.pack()

        # Bind <Return> to unlock
        self.bind("<Return>", lambda _e: self._on_unlock())

    # ------------------------------------------------------------------
    # Business logic
    # ------------------------------------------------------------------
    def _on_unlock(self) -> None:
        """Validate and open main app if correct."""
        raw = self.password_var.get().encode()
        if hashlib.sha256(raw).hexdigest() == MASTER_HASH:
            self.destroy()  # close login window
            main_app = LockGuardiumApp()
            main_app.mainloop()
        else:
            self.error_lbl.configure(text="Incorrect master password.")
            self.password_var.set("")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    LoginWindow().mainloop()
