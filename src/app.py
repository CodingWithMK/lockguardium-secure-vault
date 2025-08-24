'''lockguardium_ui_ttk.py
A polished dashboard UI for a password‑manager application implemented with
**ttkbootstrap**.

Enhanced sidebar with custom styled buttons:
    • Black background with green rounded borders
    • Smooth hover animations
    • Modern visual design
'''
from __future__ import annotations

import datetime
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap.widgets import Meter

# ---------------------------------------------------------------------------
#  Colour palette
# ---------------------------------------------------------------------------
BG_DARK      = '#121417'      # window background
BG_ELEVATION = '#1A1C1F'      # elevation panels / sidebar / cards
ACCENT       = '#17C964'      # green highlight
TEXT_LIGHT   = '#E1E1E1'      # primary text colour


class LockGuardiumApp(tb.Window):
    """Main dashboard window."""

    def __init__(self) -> None:
        super().__init__(themename='darkly')  # base dark theme
        self._apply_global_style()

        self.title('LockGuardium – Dashboard')
        self.geometry('1152x768')
        self.minsize(960, 640)

        # ---- Root grid ---------------------------------------------------
        self.columnconfigure(1, weight=1)   # sidebar fixed in col‑0
        self.rowconfigure(1, weight=1)      # toolbar fixed in row‑0

        self._build_sidebar()
        self._build_toolbar()
        self._build_main_grid()

    # ------------------------------------------------------------------
    #  Styling helper
    # ------------------------------------------------------------------
    def _apply_global_style(self) -> None:
        """Set uniform colours across ttk/ttkbootstrap widgets."""
        style = self.style

        # Base widgets ----------------------------------------------------
        style.configure('TFrame',   background=BG_ELEVATION)
        style.configure('TLabel',   background=BG_ELEVATION, foreground=TEXT_LIGHT)
        style.configure('TButton',  background=BG_ELEVATION, foreground=TEXT_LIGHT)
        style.configure('TEntry',   fieldbackground=BG_ELEVATION, foreground=TEXT_LIGHT)
        style.configure('Treeview', background=BG_ELEVATION, foreground=TEXT_LIGHT,
                        fieldbackground=BG_ELEVATION)
        style.configure('Treeview.Heading', background=BG_ELEVATION,
                        foreground=TEXT_LIGHT)

        # Custom Sidebar Button Styles -----------------------------------
        
        # Normal sidebar button (inactive)
        style.configure('Sidebar.TButton',
                       background='#000000',           # siyah arka plan
                       foreground=TEXT_LIGHT,          # beyaz yazı
                       borderwidth=2,                  # border kalınlığı
                       relief='solid',                 # border tipi
                       bordercolor=ACCENT,             # yeşil border
                       focuscolor='none',              # focus border kaldır
                       font=('Segoe UI', 10),
                       padding=(15, 12))               # içerik boşluğu
        
        # Hover state
        style.map('Sidebar.TButton',
                 background=[('active', ACCENT),      # hover'da yeşil arka plan
                            ('pressed', ACCENT)],     # basıldığında yeşil
                 foreground=[('active', '#000000'),   # hover'da siyah yazı
                            ('pressed', '#000000')],  # basıldığında siyah yazı
                 bordercolor=[('active', ACCENT),
                             ('pressed', ACCENT)])
        
        # Active sidebar button (seçili)
        style.configure('SidebarActive.TButton',
                       background=ACCENT,              # yeşil arka plan
                       foreground='#000000',           # siyah yazı
                       borderwidth=2,
                       relief='solid',
                       bordercolor=ACCENT,
                       focuscolor='none',
                       font=('Segoe UI', 10, 'bold'),  # kalın yazı
                       padding=(15, 12))
        
        # Active button hover
        style.map('SidebarActive.TButton',
                 background=[('active', '#20E070'),   # daha parlak yeşil
                            ('pressed', '#20E070')],
                 bordercolor=[('active', '#20E070'),
                             ('pressed', '#20E070')])

        # Accent colour
        style.colors.set('success', ACCENT)  # used by Meter

        # Root background
        self.configure(background=BG_DARK)

    # ------------------------------------------------------------------
    #  SIDEBAR
    # ------------------------------------------------------------------
    def _build_sidebar(self) -> None:
        sidebar = tb.Frame(self, width=180)
        sidebar.grid(row=0, column=0, rowspan=2, sticky='nsw')
        sidebar.grid_propagate(False)  # keep width

        logo = tb.Label(sidebar, text='🔒', font=('Segoe UI Emoji', 32))
        logo.pack(pady=(20, 40))

        nav_items = [
            ('Vault', '💼'),
            ('All Items', '📄'),
            ('Favorites', '⭐'),
            ('Settings', '⚙️'),
        ]
        
        # Butonları saklamak için
        self.nav_buttons = []
        
        for idx, (name, icon) in enumerate(nav_items):
            # İlk buton (Vault) aktif, diğerleri normal
            if idx == 0:
                style_name = 'SidebarActive.TButton'
            else:
                style_name = 'Sidebar.TButton'
            
            btn = tb.Button(sidebar, 
                           text=f'{icon}  {name}', 
                           style=style_name,
                           width=14, 
                           cursor='hand2',
                           command=lambda i=idx: self._switch_nav(i))
            btn.pack(pady=6, padx=12, fill='x')
            self.nav_buttons.append(btn)

    def _switch_nav(self, selected_idx: int) -> None:
        """Navigate between sidebar items"""
        for idx, btn in enumerate(self.nav_buttons):
            if idx == selected_idx:
                btn.configure(style='SidebarActive.TButton')
            else:
                btn.configure(style='Sidebar.TButton')

    # ------------------------------------------------------------------
    #  TOP TOOLBAR
    # ------------------------------------------------------------------
    def _build_toolbar(self) -> None:
        toolbar = tb.Frame(self, height=48)
        toolbar.grid(row=0, column=1, sticky='new')
        toolbar.grid_columnconfigure(1, weight=1)

        search = tb.Entry(toolbar)
        search.insert(0, 'Search…')
        search.grid(row=0, column=1, sticky='ew', padx=(16, 8), pady=8)

        settings_btn = tb.Button(toolbar, text='⚙️', bootstyle='secondary', width=3)
        settings_btn.grid(row=0, column=2, padx=(0, 16), pady=8)

    # ------------------------------------------------------------------
    #  MAIN DASHBOARD GRID (2×2)
    # ------------------------------------------------------------------
    def _build_main_grid(self) -> None:
        board = tb.Frame(self)
        board.grid(row=1, column=1, sticky='nsew', padx=16, pady=16)

        for i in range(2):
            board.columnconfigure(i, weight=1, uniform='col')
            board.rowconfigure(i, weight=1, uniform='row')

        # Metric cards ----------------------------------------------------
        self._metric_card(board, 0, 0, '120', 'Passwords')
        self._meter_card(board,  0, 1, 75, 'Passkey Usage')
        self._metric_card(board, 1, 0, '18',  'Secure Notes')
        self._activity_card(board, 1, 1)

    # ------------------------------------------------------------------
    #  Card helpers
    # ------------------------------------------------------------------
    def _metric_card(self, parent, row: int, col: int, value: str, label: str) -> None:
        card = tb.Frame(parent, padding=10, style='TFrame', relief='flat')
        card.grid(row=row, column=col, sticky='nsew', padx=8, pady=8)

        tb.Label(card, text=value, font=('Segoe UI', 48, 'bold'),
                 foreground=ACCENT).place(relx=0.5, rely=0.35, anchor='center')
        tb.Label(card, text=label, font=('Segoe UI', 12)).place(relx=0.5, rely=0.6,
                                                                anchor='center')

    def _meter_card(self, parent, row: int, col: int, percent: int, label: str) -> None:
        card = tb.Frame(parent, padding=10, style='TFrame')
        card.grid(row=row, column=col, sticky='nsew', padx=8, pady=8)

        # Black canvas backdrop so the circular arc stands out
        canvas = tb.Frame(card, width=240, height=240, style='TFrame')
        canvas.pack(expand=True)

        Meter(canvas,
              metersize=200,
              amounttotal=100,
              amountused=percent,
              bootstyle='success',
              subtext=label,
              subtextfont=('Segoe UI', 10),
              textfont=('Segoe UI', 14, 'bold'),
              stripethickness=12).place(relx=0.5, rely=0.5, anchor='center')

    def _activity_card(self, parent, row: int, col: int) -> None:
        card = tb.Frame(parent, padding=10, style='TFrame')
        card.grid(row=row, column=col, sticky='nsew', padx=8, pady=8)
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        tb.Label(card, text='Recent Activity', font=('Segoe UI', 14, 'bold')).grid(
            row=0, column=0, sticky='w', pady=(0, 6))

        tree = tb.Treeview(card, columns=('Action', 'Time'), show='headings', height=4)
        tree.heading('Action', text='Action')
        tree.heading('Time',   text='When')
        tree.column('Action', anchor='w', width=160)
        tree.column('Time',   anchor='e', width=120)
        tree.grid(row=1, column=0, sticky='nsew')

        # Sample rows -----------------------------------------------------
        samples = [
            ('📧 Email', '2 minutes ago'),
            ('🔒 Bank',  '1 hour ago'),
            ('☁️ Cloud', '3 hours ago'),
            ('🛡️ Social', '1 day ago'),
        ]
        for act, when in samples:
            tree.insert('', 'end', values=(act, when))


if __name__ == '__main__':
    LockGuardiumApp().mainloop()