# lockguardium_ui.py
# UI-only skeleton for LockGuardium password manager (ttkbootstrap)
# Theme: darkly + neon-green accents
# NOTE: No business logic is implemented; all handlers are placeholders.

import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap.widgets import Meter
import datetime
from tkinter import messagebox

ACCENT = "#17C964"  # neon-green accent used across the UI


class StatCard(tb.Frame):
    """Reusable card with a bold number/title and a subtitle."""

    def __init__(self, master, title: str, value: str = "", icon: str = "", **kwargs):
        super().__init__(master, bootstyle="dark", padding=16, **kwargs)
        self.configure(borderwidth=0)
        self.columnconfigure(1, weight=1)

        # Optional icon (emoji as lightweight placeholder)
        if icon:
            tb.Label(self, text=icon, font=("Inter", 20)).grid(row=0, column=0, padx=(0, 10), sticky=W)

        self.value_lbl = tb.Label(
            self, text=value, font=("Inter", 28, "bold"), foreground=ACCENT
        )
        self.value_lbl.grid(row=0, column=1, sticky=W)

        self.title_lbl = tb.Label(
            self, text=title, font=("Inter", 11), bootstyle="secondary"
        )
        self.title_lbl.grid(row=1, column=1, sticky=W)

        # Card aesthetics
        self.configure(style="Card.TFrame")


class DashboardPage(tb.Frame):
    """Landing page: big welcome, search, and high-level stats."""

    def __init__(self, master, on_search, **kwargs):
        super().__init__(master, padding=20, **kwargs)
        self.columnconfigure(0, weight=1)

        # Welcome headline
        self.welcome = tb.Label(
            self,
            text="Welcome, back!",
            font=("Inter", 40, "bold"),
            foreground=ACCENT,
        )
        self.welcome.grid(row=0, column=0, sticky=W, pady=(10, 16))

        # Search under headline
        self.search = self._build_search(self, on_search)
        self.search.grid(row=1, column=0, sticky=EW, pady=(0, 18))
        self.columnconfigure(0, weight=1)

        # Stats row
        stats_row = tb.Frame(self)
        stats_row.grid(row=2, column=0, sticky=EW)
        for i in range(4):
            stats_row.columnconfigure(i, weight=1, uniform="stats")

        self.card_passwords = StatCard(stats_row, "Passwords", "120", "🔐")
        self.card_passwords.grid(row=0, column=0, padx=8, pady=8, sticky=NSEW)

        # Donut meter for passkey usage
        meter_card = tb.Frame(stats_row, padding=16, style="Card.TFrame")
        meter_card.grid(row=0, column=1, padx=8, pady=8, sticky=NSEW)
        Meter(
            meter_card,
            amountused=75,
            metersize=130,
            padding=0,
            stripethickness=6,
            amounttotal=100,
            subtext="Passkey Usage",
            interactive=False,
            bootstyle="success",
        ).pack(anchor=W)
        tb.Label(meter_card, text="YubiKey / Platform Passkey adoption", bootstyle="secondary").pack(anchor=W, pady=(8, 0))

        self.card_notes = StatCard(stats_row, "Secure Notes", "18", "🗒️")
        self.card_notes.grid(row=0, column=2, padx=8, pady=8, sticky=NSEW)

        # Recent activity card
        activity = tb.Frame(stats_row, padding=16, style="Card.TFrame")
        activity.grid(row=0, column=3, padx=8, pady=8, sticky=NSEW)
        tb.Label(activity, text="Recent Activity", font=("Inter", 12, "bold")).pack(anchor=W)
        items = [
            ("Email", "2 minutes ago"),
            ("Bank", "1 hour ago"),
            ("Cloud", "3 hours ago"),
            ("Social", "1 day ago"),
        ]
        for name, when in items:
            row = tb.Frame(activity)
            row.pack(fill=X, pady=4)
            tb.Label(row, text=f"• {name}").pack(side=LEFT)
            tb.Label(row, text=when, bootstyle="secondary").pack(side=RIGHT)

    # --- helpers
    def _build_search(self, parent, on_search):
        entry = tb.Entry(parent)
        placeholder = "Search…"
        entry.insert(0, placeholder)
        entry.configure(foreground="#7a7f87")

        def on_focus_in(_):
            if entry.get() == placeholder:
                entry.delete(0, END)
                entry.configure(foreground="white")

        def on_focus_out(_):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.configure(foreground="#7a7f87")

        def on_return(_):
            query = entry.get()
            if query == placeholder:
                query = ""
            on_search(query)

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        entry.bind("<Return>", on_return)
        return entry


class VaultPage(tb.Frame):
    """Vault page with toolbar + table listing (Treeview)."""

    def __init__(self, master, **kwargs):
        super().__init__(master, padding=16, **kwargs)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # Toolbar
        toolbar = tb.Frame(self)
        toolbar.grid(row=0, column=0, sticky=EW, pady=(0, 8))
        tb.Label(toolbar, text="Vault", font=("Inter", 14, "bold")).pack(side=LEFT)

        btn_new = tb.Button(toolbar, text="New", bootstyle="success-outline", command=self._on_new)
        btn_edit = tb.Button(toolbar, text="Edit", bootstyle="secondary", command=self._on_edit)
        btn_delete = tb.Button(toolbar, text="Delete", bootstyle="danger", command=self._on_delete)
        btn_copy = tb.Button(toolbar, text="Copy", bootstyle="info", command=self._on_copy)
        for b in (btn_new, btn_edit, btn_delete, btn_copy):
            b.pack(side=LEFT, padx=5)

        # Search
        search = tb.Entry(self)
        search.insert(0, "Search in vault…")
        search.configure(foreground="#7a7f87")
        search.grid(row=1, column=0, sticky=EW, pady=(0, 8))

        def clear_placeholder(_):
            if search.get() == "Search in vault…":
                search.delete(0, END)
                search.configure(foreground="white")

        def restore_placeholder(_):
            if not search.get():
                search.insert(0, "Search in vault…")
                search.configure(foreground="#7a7f87")

        search.bind("<FocusIn>", clear_placeholder)
        search.bind("<FocusOut>", restore_placeholder)

        # Table
        cols = ("name", "username", "url", "updated")
        self.table = tb.Treeview(self, columns=cols, show="headings", height=12, bootstyle="dark")
        self.table.grid(row=2, column=0, sticky=NSEW)
        self.table.heading("name", text="Name")
        self.table.heading("username", text="Username")
        self.table.heading("url", text="URL")
        self.table.heading("updated", text="Updated")
        self.table.column("name", width=200, anchor=W)
        self.table.column("username", width=180, anchor=W)
        self.table.column("url", width=260, anchor=W)
        self.table.column("updated", width=150, anchor=W)

        vsb = tb.Scrollbar(self, command=self.table.yview, orient=VERTICAL)
        vsb.grid(row=2, column=1, sticky=NS)
        self.table.configure(yscroll=vsb.set)

        # Sample rows
        sample = [
            ("Gmail", "musab", "https://mail.google.com", "2025-08-10 21:33"),
            ("Bank", "m.kaya", "https://bank.example", "2025-08-08 09:12"),
            ("GitHub", "mkaya", "https://github.com", "2025-08-01 14:02"),
        ]
        for r in sample:
            self.table.insert("", END, values=r)

        # Status bar
        status = tb.Frame(self, bootstyle="dark")
        status.grid(row=3, column=0, columnspan=2, sticky=EW, pady=(8, 0))
        self.count_lbl = tb.Label(status, text=f"{len(sample)} items", bootstyle="secondary")
        self.count_lbl.pack(side=LEFT)

    # placeholder handlers
    def _on_new(self): messagebox.showinfo("New", "New item dialog (UI only).")
    def _on_edit(self): messagebox.showinfo("Edit", "Edit dialog (UI only).")
    def _on_delete(self): messagebox.showwarning("Delete", "Delete confirmation (UI only).")
    def _on_copy(self): messagebox.showinfo("Copy", "Copied to clipboard (UI only).")


class FavoritesPage(tb.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, padding=16, **kwargs)
        self.columnconfigure(0, weight=1)
        tb.Label(self, text="Favorites", font=("Inter", 14, "bold")).grid(row=0, column=0, sticky=W, pady=(0, 8))
        tb.Label(self, text="Pinned shortcuts to your most-used items.", bootstyle="secondary").grid(row=1, column=0, sticky=W)

        wrap = tb.Frame(self)
        wrap.grid(row=2, column=0, sticky=EW, pady=12)
        for i in range(3):
            wrap.columnconfigure(i, weight=1, uniform="fav")

        for i, name in enumerate(("Email", "Bank", "GitHub")):
            card = StatCard(wrap, title=name, value="★ Favorite")
            card.grid(row=0, column=i, padx=8, pady=8, sticky=NSEW)


class CategoriesPage(tb.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, padding=16, **kwargs)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        tb.Label(self, text="Categories", font=("Inter", 14, "bold")).grid(row=0, column=0, sticky=NW, padx=(0, 8))

        # Left: category list
        left = tb.Frame(self)
        left.grid(row=1, column=0, sticky=NS)
        tb.Label(left, text="Groups", bootstyle="secondary").pack(anchor=W, pady=(0, 6))
        self.cat_list = tb.Treeview(left, height=12)
        self.cat_list.pack(fill=Y)
        for c in ("All", "Work", "Personal", "Finance", "Social"):
            self.cat_list.insert("", "end", text=c)

        # (İsteğe bağlı) İlk öğeyi seçili getir
        children = self.cat_list.get_children()
        if children:
            self.cat_list.selection_set(children[0])
            self.cat_list.focus(children[0])

        tb.Button(left, text="Add Group", bootstyle="success").pack(fill=X, pady=(8, 4))
        tb.Button(left, text="Rename", bootstyle="secondary").pack(fill=X, pady=4)
        tb.Button(left, text="Remove", bootstyle="danger").pack(fill=X, pady=4)

        # Right: items for selected category
        right = tb.Frame(self)
        right.grid(row=1, column=1, sticky=NSEW)
        right.columnconfigure(0, weight=1)
        tb.Label(right, text="Items in selected group", bootstyle="secondary").grid(row=0, column=0, sticky=W, pady=(0, 6))

        cols = ("name", "username")
        tv = tb.Treeview(right, columns=cols, show="headings", height=10, bootstyle="dark")
        tv.grid(row=1, column=0, sticky=NSEW)
        tv.heading("name", text="Name")
        tv.heading("username", text="Username")
        tv.column("name", width=240, anchor=W)
        tv.column("username", width=200, anchor=W)
        for r in (("Gmail", "musab"), ("Bank", "m.kaya"), ("GitHub", "mkaya")):
            tv.insert("", END, values=r)


class SettingsPage(tb.Frame):
    def __init__(self, master, on_theme_change, **kwargs):
        super().__init__(master, padding=16, **kwargs)
        self.columnconfigure(0, weight=1)
        tb.Label(self, text="Settings", font=("Inter", 14, "bold")).grid(row=0, column=0, sticky=W, pady=(0, 8))

        card = tb.Labelframe(self, text="General", padding=16)
        card.grid(row=1, column=0, sticky=EW, pady=8)

        # Theme
        row = tb.Frame(card)
        row.pack(fill=X, pady=6)
        tb.Label(row, text="Theme").pack(side=LEFT)
        theme_cmb = tb.Combobox(row, values=["darkly", "superhero", "cyborg", "solar", "simplex"], width=18)
        theme_cmb.set("darkly")
        theme_cmb.pack(side=LEFT, padx=8)
        tb.Button(row, text="Apply", bootstyle="success", command=lambda: on_theme_change(theme_cmb.get())).pack(side=LEFT)

        # Language
        row2 = tb.Frame(card)
        row2.pack(fill=X, pady=6)
        tb.Label(row2, text="Language").pack(side=LEFT)
        lang = tb.Combobox(row2, values=["English", "Türkçe"], width=18)
        lang.set("English")
        lang.pack(side=LEFT, padx=8)

        # Lock timeout
        row3 = tb.Frame(card)
        row3.pack(fill=X, pady=6)
        tb.Label(row3, text="Auto-lock (minutes)").pack(side=LEFT)
        spin = tb.Spinbox(row3, from_=1, to=120, width=6)
        spin.set(10)
        spin.pack(side=LEFT, padx=8)

        # Toggles
        toggles = tb.Labelframe(self, text="Security", padding=16)
        toggles.grid(row=2, column=0, sticky=EW, pady=8)

        self.chk_clip = tb.Checkbutton(toggles, text="Auto-clear clipboard after copy", bootstyle="round-toggle")
        self.chk_clip.invoke()  # default on (visual)
        self.chk_clip.pack(anchor=W, pady=4)

        self.chk_bio = tb.Checkbutton(toggles, text="Enable biometrics / passkeys", bootstyle="round-toggle")
        self.chk_bio.pack(anchor=W, pady=4)

        actions = tb.Frame(self)
        actions.grid(row=3, column=0, sticky=EW, pady=8)
        tb.Button(actions, text="Export", bootstyle="secondary").pack(side=LEFT)
        tb.Button(actions, text="Import", bootstyle="secondary").pack(side=LEFT, padx=6)
        tb.Button(actions, text="Save", bootstyle="success").pack(side=RIGHT)


class LockGuardiumApp(tb.Window):
    """Main window with left sidebar, top bar, and swappable pages."""

    def __init__(self):
        super().__init__(themename="darkly")
        self.title("LockGuardium – Password Manager (UI-only)")
        self.geometry("1280x800")
        self.minsize(1120, 680)
        self.configure(bg="#0f1114")

        self._apply_styles()

        # Layout: 2 columns (sidebar, main)
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Sidebar
        self._build_sidebar()

        # Main region
        main = tb.Frame(self, padding=0)
        main.grid(row=0, column=1, sticky=NSEW)
        main.rowconfigure(1, weight=1)
        main.columnconfigure(0, weight=1)

        # Top bar (search + settings)
        self._build_topbar(main)

        # Page container
        self.page_container = tb.Frame(main, padding=0)
        self.page_container.grid(row=1, column=0, sticky=NSEW)
        self.page_container.rowconfigure(0, weight=1)
        self.page_container.columnconfigure(0, weight=1)

        # Pages
        self.pages = {}
        self._init_pages()

        # Default route
        self.show_page("Dashboard")

        # Shortcuts
        self.bind_all("<Control-n>", lambda e: messagebox.showinfo("Shortcut", "Ctrl+N pressed (UI only)."))
        self.bind_all("<Control-f>", lambda e: self.search_entry.focus_set())

    # ---- UI sections
    def _apply_styles(self):
        style = self.style
        style.configure("Card.TFrame", background="#1c1e22")
        style.configure("Accent.TLabel", foreground=ACCENT, font=("Inter", 42, "bold"))
        style.configure("Sidebar.TFrame", background="#15181c")
        style.configure("Sidebar.TButton", font=("Inter", 11))
        # Make success color align with our accent
        style.colors.success = ACCENT

    def _build_sidebar(self):
        sidebar = tb.Frame(self, padding=(12, 16), style="Sidebar.TFrame")
        sidebar.grid(row=0, column=0, sticky=NS)
        sidebar.rowconfigure(10, weight=1)

        # Logo
        logo = tb.Label(sidebar, text="🛡️  LockGuardium", font=("Inter", 13, "bold"))
        logo.grid(row=0, column=0, sticky=W, pady=(0, 16))

        # Nav buttons
        self._nav_buttons = {}
        for i, name in enumerate(("Dashboard", "Vault", "Favorites", "Categories", "Settings"), start=1):
            btn = tb.Button(
                sidebar,
                text=name,
                bootstyle="success" if name == "Dashboard" else "secondary",
                style="Sidebar.TButton",
                width=18,
                command=lambda n=name: self._on_nav(n),
            )
            btn.grid(row=i, column=0, sticky=EW, pady=4)
            self._nav_buttons[name] = btn

        # Footer
        footer = tb.Label(sidebar, text=f"v0.1 • {datetime.date.today():%Y-%m-%d}", bootstyle="secondary")
        footer.grid(row=11, column=0, sticky=SW, pady=(12, 0))

    def _build_topbar(self, parent):
        topbar = tb.Frame(parent, padding=(16, 12))
        topbar.grid(row=0, column=0, sticky=EW)
        topbar.columnconfigure(0, weight=1)

        # Search
        self.search_entry = tb.Entry(topbar)
        self.search_entry.insert(0, "Search…")
        self.search_entry.configure(foreground="#7a7f87")
        self.search_entry.grid(row=0, column=0, sticky=EW, padx=(0, 8))

        def clear_placeholder(_):
            if self.search_entry.get() == "Search…":
                self.search_entry.delete(0, END)
                self.search_entry.configure(foreground="white")

        def restore_placeholder(_):
            if not self.search_entry.get():
                self.search_entry.insert(0, "Search…")
                self.search_entry.configure(foreground="#7a7f87")

        self.search_entry.bind("<FocusIn>", clear_placeholder)
        self.search_entry.bind("<FocusOut>", restore_placeholder)
        self.search_entry.bind("<Return>", lambda e: self._do_search(self.search_entry.get()))

        # Settings (quick)
        tb.Button(topbar, text="⚙", width=3, bootstyle="secondary", command=lambda: self.show_page("Settings")).grid(
            row=0, column=1
        )

    def _init_pages(self):
        self.pages["Dashboard"] = DashboardPage(self.page_container, on_search=self._do_search)
        self.pages["Vault"] = VaultPage(self.page_container)
        self.pages["Favorites"] = FavoritesPage(self.page_container)
        self.pages["Categories"] = CategoriesPage(self.page_container)
        self.pages["Settings"] = SettingsPage(self.page_container, on_theme_change=self._apply_theme)

        # grid all pages on same cell; raise the active one
        for name, frame in self.pages.items():
            frame.grid(row=0, column=0, sticky=NSEW)

    # ---- routing & actions
    def show_page(self, name: str):
        frame = self.pages.get(name)
        if not frame:
            return
        frame.tkraise()
        # update sidebar button styles to reflect active
        for n, btn in self._nav_buttons.items():
            btn.configure(bootstyle="success" if n == name else "secondary")

    def _on_nav(self, name):
        self.show_page(name)

    def _do_search(self, query: str):
        if query.strip() == "" or query.strip() == "Search…":
            messagebox.showinfo("Search", "Type something to search (UI only).")
        else:
            messagebox.showinfo("Search", f"Searching for: {query} (UI only)")

    def _apply_theme(self, themename: str):
        try:
            self.style.theme_use(themename)
        except Exception:
            messagebox.showerror("Theme", f"Theme '{themename}' is not available.")
            return
        # Re-apply our accent tweaks after theme switch
        self._apply_styles()

if __name__ == "__main__":
    app = LockGuardiumApp()
    app.mainloop()
