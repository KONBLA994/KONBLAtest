#!/usr/bin/env python3
"""
K-Pricer V2 - Gaming Account Pricing Calculator (Redesigned)
A cyberpunk-themed pricing tool for Eldorado.gg sellers.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import re
import json
import os
import math

# ─── Color Palette: Cyberpunk Neon ──────────────────────────────────────────────
BG_DARK      = "#080818"
BG_PANEL     = "#0e0e28"
BG_CARD      = "#141438"
BG_INPUT     = "#1c1c48"
BG_SIDEBAR   = "#0a0a22"
NEON_CYAN    = "#00e5ff"
NEON_PINK    = "#ff2d95"
NEON_GREEN   = "#39ff14"
NEON_ORANGE  = "#ff9100"
NEON_PURPLE  = "#b84dff"
NEON_RED     = "#ff1744"
TEXT_BRIGHT  = "#eaeaff"
TEXT_DIM     = "#7575a3"
TEXT_MUTED   = "#4a4a70"
BORDER_GLOW  = "#2a2a60"
FONT         = "Consolas"

# ─── Default Owner Costs (EGP) ─────────────────────────────────────────────────
DEFAULT_PRICES = {
    "Rocket League": [
        ("Ranked Ready", 115), ("Bronze", 140), ("Silver", 145),
        ("Gold", 150), ("Platinum", 170), ("Diamond", 200),
        ("Champion", 260), ("Grand Champion", 425), ("SSL", 850),
    ],
    "Overwatch": [
        ("20 Wins", 95), ("Silver", 200), ("Gold", 200),
        ("Platinum", 230), ("Diamond", 350), ("Master", 600),
        ("GM", 1300), ("Bronze 1 Role", 200), ("Bronze 3 Roles", 450),
    ],
    "Apex Legends": [
        ("Ranked Ready Rookie", 230), ("Ranked Ready Bronze", 230),
        ("Ranked Ready Silver", 230), ("Gold Level 23+", 300),
        ("Platinum Level 23+", 400), ("Diamond Level 35+", 600),
        ("Master Level 50+", 1100),
    ],
    "Marvel Rivals": [
        ("Level 15", 180), ("Silver", 250), ("Gold", 300),
        ("Platinum", 380), ("Diamond", 530), ("GM", 800),
        ("Celestial", 1500),
    ],
    "Rainbow Six Siege": [
        ("Level 50", 475),
    ],
}

# ─── Smart Filters ──────────────────────────────────────────────────────────────
SMART_FILTERS = {
    "Rocket League": {
        "Ranked Ready": {
            "must_have": [],
            "must_not": ["champion", "grand", "ssl", "diamond", "platinum",
                         "gold", "silver", "bronze", "reward", "credit",
                         "xbox", "playstation"],
            "price_range": (1, 12),
        },
        "Bronze": {
            "must_have": ["bronze"],
            "must_not": ["champion", "grand", "ssl", "diamond", "platinum",
                         "reward", "credit", "xbox", "playstation"],
            "price_range": (1, 15),
        },
        "Silver": {
            "must_have": ["silver"],
            "must_not": ["champion", "grand", "ssl", "diamond", "platinum",
                         "reward", "credit", "xbox", "playstation"],
            "price_range": (1, 15),
        },
        "Gold": {
            "must_have": ["gold"],
            "must_not": ["champion", "grand", "ssl", "diamond", "platinum",
                         "reward", "credit", "xbox", "playstation"],
            "price_range": (1, 18),
        },
        "Platinum": {
            "must_have": ["platinum"],
            "must_not": ["champion", "grand", "ssl", "diamond",
                         "reward", "credit", "xbox", "playstation"],
            "price_range": (2, 20),
        },
        "Diamond": {
            "must_have": ["diamond"],
            "must_not": ["champion", "grand", "ssl", "reward", "credit",
                         "x2", "x3", "2x", "3x"],
            "price_range": (4, 25),
        },
        "Champion": {
            "must_have": ["champion"],
            "must_not": ["grand champion", "ssl", "reward", "credit", "x2", "x3"],
            "price_range": (5, 35),
        },
        "Grand Champion": {
            "must_have": ["grand champion"],
            "must_not": ["ssl", "reward", "credit"],
            "price_range": (10, 60),
        },
        "SSL": {
            "must_have": ["ssl"],
            "must_not": ["reward", "credit"],
            "price_range": (20, 120),
        },
    },
    "Overwatch": {
        "20 Wins": {"must_have": [], "must_not": ["silver", "gold", "platinum", "diamond", "master", "gm", "grandmaster", "bronze"], "price_range": (1, 15)},
        "Silver": {"must_have": ["silver"], "must_not": ["gold", "platinum", "diamond", "master", "gm", "grandmaster"], "price_range": (2, 25)},
        "Gold": {"must_have": ["gold"], "must_not": ["platinum", "diamond", "master", "gm", "grandmaster"], "price_range": (2, 30)},
        "Platinum": {"must_have": ["platinum"], "must_not": ["diamond", "master", "gm", "grandmaster"], "price_range": (3, 35)},
        "Diamond": {"must_have": ["diamond"], "must_not": ["master", "gm", "grandmaster"], "price_range": (5, 50)},
        "Master": {"must_have": ["master"], "must_not": ["gm", "grandmaster"], "price_range": (8, 80)},
        "GM": {"must_have": ["gm"], "must_not": [], "price_range": (15, 150)},
        "Bronze 1 Role": {"must_have": ["bronze", "1 role"], "must_not": ["3 role"], "price_range": (2, 25)},
        "Bronze 3 Roles": {"must_have": ["bronze", "3 role"], "must_not": [], "price_range": (5, 50)},
    },
    "Apex Legends": {
        "Ranked Ready Rookie": {"must_have": ["rookie"], "must_not": ["bronze", "silver", "gold", "platinum", "diamond", "master"], "price_range": (1, 20)},
        "Ranked Ready Bronze": {"must_have": ["bronze"], "must_not": ["silver", "gold", "platinum", "diamond", "master"], "price_range": (1, 20)},
        "Ranked Ready Silver": {"must_have": ["silver"], "must_not": ["gold", "platinum", "diamond", "master"], "price_range": (1, 25)},
        "Gold Level 23+": {"must_have": ["gold"], "must_not": ["platinum", "diamond", "master"], "price_range": (3, 35)},
        "Platinum Level 23+": {"must_have": ["platinum"], "must_not": ["diamond", "master"], "price_range": (5, 50)},
        "Diamond Level 35+": {"must_have": ["diamond"], "must_not": ["master"], "price_range": (8, 70)},
        "Master Level 50+": {"must_have": ["master"], "must_not": [], "price_range": (15, 130)},
    },
    "Marvel Rivals": {
        "Level 15": {"must_have": [], "must_not": ["silver", "gold", "platinum", "diamond", "gm", "grandmaster", "celestial"], "price_range": (1, 20)},
        "Silver": {"must_have": ["silver"], "must_not": ["gold", "platinum", "diamond", "gm", "grandmaster", "celestial"], "price_range": (2, 30)},
        "Gold": {"must_have": ["gold"], "must_not": ["platinum", "diamond", "gm", "grandmaster", "celestial"], "price_range": (3, 40)},
        "Platinum": {"must_have": ["platinum"], "must_not": ["diamond", "gm", "grandmaster", "celestial"], "price_range": (5, 50)},
        "Diamond": {"must_have": ["diamond"], "must_not": ["gm", "grandmaster", "celestial"], "price_range": (7, 65)},
        "GM": {"must_have": ["gm"], "must_not": ["celestial"], "price_range": (10, 100)},
        "Celestial": {"must_have": ["celestial"], "must_not": [], "price_range": (20, 180)},
    },
    "Rainbow Six Siege": {
        "Level 50": {"must_have": [], "must_not": [], "price_range": (5, 60)},
    },
}

# ─── Game Icons (emoji-like symbols) ────────────────────────────────────────────
GAME_ICONS = {
    "Rocket League": ">>",
    "Overwatch": "<>",
    "Apex Legends": "^^",
    "Marvel Rivals": "**",
    "Rainbow Six Siege": "##",
}

PRICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices_v2.json")


def load_prices():
    if os.path.exists(PRICES_FILE):
        try:
            with open(PRICES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return {g: [(r, c) for r, c in ranks] for g, ranks in DEFAULT_PRICES.items()}


def save_prices(prices):
    with open(PRICES_FILE, "w", encoding="utf-8") as f:
        json.dump(prices, f, indent=2, ensure_ascii=False)


def parse_market_data(text):
    blocks = re.split(r"\[\d+\]\s*", text)
    listings = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        lines = block.split("\n")
        name = lines[0].strip()
        seller_m = re.search(r"Seller\s*:\s*(.+)", block)
        price_m = re.search(r"Price\s*:\s*\$([0-9.]+)", block)
        reviews_m = re.search(r"Reviews\s*:\s*(\d+)", block)
        pct_m = re.search(r"\(([0-9.]+)%\)", block)
        platform_m = re.search(r"Platform\s*:\s*(.+)", block)
        if not price_m:
            continue
        price = float(price_m.group(1))
        reviews = int(reviews_m.group(1)) if reviews_m else 0
        pct = float(pct_m.group(1)) if pct_m else 0.0
        if pct > 100:
            pct = 0.0
        listings.append({
            "name": name,
            "seller": seller_m.group(1).strip() if seller_m else "Unknown",
            "price": price,
            "reviews": reviews,
            "pct": pct,
            "platform": platform_m.group(1).strip() if platform_m else "Unknown",
        })
    return listings


def apply_smart_filter(listings, game, rank):
    filt = SMART_FILTERS.get(game, {}).get(rank)
    total = len(listings)
    if not filt:
        return listings, {"total": total, "noise": 0, "clean": total}
    must_have = filt["must_have"]
    must_not = filt["must_not"]
    pmin, pmax = filt["price_range"]
    filtered = []
    for lst in listings:
        name_lower = lst["name"].lower()
        price = lst["price"]
        if price < pmin or price > pmax:
            continue
        if must_have and not all(kw in name_lower for kw in must_have):
            continue
        if any(kw in name_lower for kw in must_not):
            continue
        filtered.append(lst)
    if len(filtered) < 3:
        filtered = [l for l in listings if pmin <= l["price"] <= pmax]
    noise = total - len(filtered)
    return filtered, {"total": total, "noise": noise, "clean": len(filtered)}


def calculate_price(owner_cost_egp, target_profit_egp, usd_rate, my_reviews,
                    competitor_avg_reviews):
    required_usd = (owner_cost_egp + target_profit_egp) / (0.90 * 0.88 * usd_rate)
    if competitor_avg_reviews > 0:
        ratio = my_reviews / competitor_avg_reviews
        bonus = max(-0.10, min(0.15, (ratio - 1) * 0.3))
    else:
        bonus = 0.0
    suggested_usd = required_usd * (1 + bonus)
    sale_price = suggested_usd
    site_fee = sale_price * 0.10
    after_site = sale_price - site_fee
    withdraw_fee = after_site * 0.12
    you_receive_usd = after_site - withdraw_fee
    you_receive_egp = you_receive_usd * usd_rate
    pay_owner_egp = owner_cost_egp
    your_profit_egp = you_receive_egp - pay_owner_egp
    return {
        "required_usd": required_usd,
        "bonus": bonus,
        "suggested_usd": suggested_usd,
        "suggested_egp": suggested_usd * usd_rate,
        "sale_price": sale_price,
        "site_fee": site_fee,
        "withdraw_fee": withdraw_fee,
        "you_receive_usd": you_receive_usd,
        "you_receive_egp": you_receive_egp,
        "pay_owner_egp": pay_owner_egp,
        "your_profit_egp": your_profit_egp,
    }


# ─── Custom Widgets ─────────────────────────────────────────────────────────────

class GlowFrame(tk.Frame):
    """A frame with a subtle glow border effect."""
    def __init__(self, parent, glow_color=BORDER_GLOW, **kw):
        kw.setdefault("bg", BG_CARD)
        kw.setdefault("highlightbackground", glow_color)
        kw.setdefault("highlightthickness", 1)
        kw.setdefault("padx", 0)
        kw.setdefault("pady", 0)
        super().__init__(parent, **kw)


class NeonButton(tk.Canvas):
    """A custom neon-styled button with hover effects."""
    def __init__(self, parent, text, command, color=NEON_CYAN, width=180,
                 height=36, font_size=10):
        super().__init__(parent, width=width, height=height,
                         bg=parent["bg"], highlightthickness=0, cursor="hand2")
        self.color = color
        self.command = command
        self.width = width
        self.height = height
        self.text = text
        self.font_size = font_size
        self._hovered = False

        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self):
        self.delete("all")
        if self._hovered:
            self.create_rectangle(2, 2, self.width - 2, self.height - 2,
                                  fill=self.color, outline=self.color, width=1)
            self.create_text(self.width // 2, self.height // 2, text=self.text,
                             font=(FONT, self.font_size, "bold"), fill="#000000")
        else:
            self.create_rectangle(2, 2, self.width - 2, self.height - 2,
                                  fill="", outline=self.color, width=2)
            self.create_text(self.width // 2, self.height // 2, text=self.text,
                             font=(FONT, self.font_size, "bold"), fill=self.color)

    def _on_enter(self, e):
        self._hovered = True
        self._draw()

    def _on_leave(self, e):
        self._hovered = False
        self._draw()

    def _on_click(self, e):
        if self.command:
            self.command()


class StatBox(tk.Frame):
    """A small stat display widget with label and value."""
    def __init__(self, parent, label, value, color=NEON_CYAN, **kw):
        super().__init__(parent, bg=BG_CARD, **kw)
        tk.Label(self, text=label, font=(FONT, 8), fg=TEXT_DIM,
                 bg=BG_CARD).pack(anchor="w")
        tk.Label(self, text=value, font=(FONT, 14, "bold"), fg=color,
                 bg=BG_CARD).pack(anchor="w")


# ─── Main Application ───────────────────────────────────────────────────────────

class KPricerV2(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("K-Pricer V2")
        self.geometry("1000x720")
        self.minsize(900, 620)
        self.configure(bg=BG_DARK)

        self.prices = load_prices()
        self.loaded_listings = []
        self.current_page = None

        # Main layout: sidebar + content
        self.sidebar = tk.Frame(self, bg=BG_SIDEBAR, width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = tk.Frame(self, bg=BG_DARK)
        self.content.pack(side="left", fill="both", expand=True)

        self._build_sidebar()
        self._build_pages()
        self._show_page("analyzer")

    # ── Sidebar ──

    def _build_sidebar(self):
        s = self.sidebar

        # Logo / Title area
        logo_frame = tk.Frame(s, bg=BG_SIDEBAR)
        logo_frame.pack(fill="x", padx=12, pady=(16, 4))
        tk.Label(logo_frame, text="K", font=(FONT, 28, "bold"),
                 fg=NEON_PINK, bg=BG_SIDEBAR).pack(side="left")
        tk.Label(logo_frame, text="-PRICER", font=(FONT, 14, "bold"),
                 fg=TEXT_BRIGHT, bg=BG_SIDEBAR).pack(side="left", pady=(8, 0))

        tk.Label(s, text="v2.0 // cyberpunk edition", font=(FONT, 7),
                 fg=TEXT_MUTED, bg=BG_SIDEBAR).pack(anchor="w", padx=14)

        # Separator
        tk.Frame(s, bg=BORDER_GLOW, height=1).pack(fill="x", padx=12, pady=(12, 8))

        # Navigation label
        tk.Label(s, text="NAVIGATION", font=(FONT, 7, "bold"),
                 fg=TEXT_MUTED, bg=BG_SIDEBAR).pack(anchor="w", padx=16, pady=(4, 6))

        # Menu items
        self.nav_buttons = {}
        nav_items = [
            ("analyzer", "[ ] Price Analyzer", NEON_CYAN),
            ("boost",    "[+] Boost Calculator", NEON_GREEN),
            ("database", "[=] Price Database", NEON_ORANGE),
            ("quick",    "[~] Quick Estimate", NEON_PURPLE),
        ]

        for page_id, label, color in nav_items:
            btn = tk.Label(s, text=label, font=(FONT, 10),
                           fg=TEXT_DIM, bg=BG_SIDEBAR, anchor="w",
                           padx=16, pady=6, cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Button-1>", lambda e, p=page_id: self._show_page(p))
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=BG_CARD))
            btn.bind("<Leave>", lambda e, b=btn, p=page_id:
                     b.configure(bg=NEON_PINK if self.current_page == p
                                 else BG_SIDEBAR))
            self.nav_buttons[page_id] = (btn, color)

        # Separator
        tk.Frame(s, bg=BORDER_GLOW, height=1).pack(fill="x", padx=12, pady=(16, 8))

        # Status area at bottom
        status_frame = tk.Frame(s, bg=BG_SIDEBAR)
        status_frame.pack(side="bottom", fill="x", padx=12, pady=12)
        tk.Label(status_frame, text="STATUS", font=(FONT, 7, "bold"),
                 fg=TEXT_MUTED, bg=BG_SIDEBAR).pack(anchor="w")
        self.status_label = tk.Label(status_frame, text="No data loaded",
                                     font=(FONT, 8), fg=NEON_RED,
                                     bg=BG_SIDEBAR, anchor="w")
        self.status_label.pack(anchor="w", pady=(2, 0))
        self.listings_count_label = tk.Label(status_frame, text="0 listings",
                                             font=(FONT, 8), fg=TEXT_DIM,
                                             bg=BG_SIDEBAR, anchor="w")
        self.listings_count_label.pack(anchor="w")

    # ── Pages ──

    def _build_pages(self):
        self.pages = {}
        self._build_analyzer_page()
        self._build_boost_page()
        self._build_database_page()
        self._build_quick_page()

    def _show_page(self, page_id):
        for pid, frame in self.pages.items():
            frame.pack_forget()
        self.pages[page_id].pack(fill="both", expand=True)
        self.current_page = page_id

        # Update nav highlights
        for pid, (btn, color) in self.nav_buttons.items():
            if pid == page_id:
                btn.configure(fg=color, bg=BG_CARD,
                              font=(FONT, 10, "bold"))
            else:
                btn.configure(fg=TEXT_DIM, bg=BG_SIDEBAR,
                              font=(FONT, 10))

    # ══════════════════════════════════════════════════════════════════════════
    #  PAGE 1: Price Analyzer (replaces "Sell Accounts")
    # ══════════════════════════════════════════════════════════════════════════

    def _build_analyzer_page(self):
        page = tk.Frame(self.content, bg=BG_DARK)
        self.pages["analyzer"] = page

        # Header
        header = tk.Frame(page, bg=BG_DARK)
        header.pack(fill="x", padx=16, pady=(12, 6))
        tk.Label(header, text="PRICE ANALYZER", font=(FONT, 18, "bold"),
                 fg=NEON_CYAN, bg=BG_DARK).pack(side="left")
        tk.Label(header, text="// market intelligence system",
                 font=(FONT, 9), fg=TEXT_MUTED, bg=BG_DARK).pack(
                     side="left", padx=(10, 0), pady=(6, 0))

        # Top bar: Load + Settings in horizontal layout
        top_bar = tk.Frame(page, bg=BG_DARK)
        top_bar.pack(fill="x", padx=16, pady=(0, 6))

        # Load section
        load_card = GlowFrame(top_bar, glow_color=NEON_CYAN)
        load_card.pack(side="left", fill="x", expand=True, padx=(0, 6))

        load_inner = tk.Frame(load_card, bg=BG_CARD)
        load_inner.pack(fill="x", padx=10, pady=8)

        NeonButton(load_inner, "LOAD DATA", self._load_files,
                   color=NEON_CYAN, width=120, height=30, font_size=9).pack(
                       side="left", padx=(0, 10))

        self.file_status = tk.Label(load_inner, text="No files loaded",
                                     font=(FONT, 9), fg=TEXT_DIM, bg=BG_CARD)
        self.file_status.pack(side="left")

        # Settings row
        settings_card = GlowFrame(top_bar, glow_color=NEON_PINK)
        settings_card.pack(side="left", fill="x", expand=True)

        sets_inner = tk.Frame(settings_card, bg=BG_CARD)
        sets_inner.pack(fill="x", padx=8, pady=6)

        for label_text, default, attr_name in [
            ("Reviews", "0", "a_reviews"),
            ("USD Rate", "50.0", "a_rate"),
            ("Profit EGP", "100", "a_profit"),
        ]:
            f = tk.Frame(sets_inner, bg=BG_CARD)
            f.pack(side="left", padx=6)
            tk.Label(f, text=label_text, font=(FONT, 7, "bold"),
                     fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
            e = tk.Entry(f, width=8, font=(FONT, 9), bg=BG_INPUT,
                         fg=TEXT_BRIGHT, insertbackground=TEXT_BRIGHT,
                         relief="flat", bd=3, highlightbackground=BORDER_GLOW,
                         highlightthickness=1)
            e.insert(0, default)
            e.pack()
            setattr(self, attr_name, e)

        # Game & Rank selection row
        sel_row = tk.Frame(page, bg=BG_DARK)
        sel_row.pack(fill="x", padx=16, pady=(0, 6))

        sel_card = GlowFrame(sel_row, glow_color=NEON_ORANGE)
        sel_card.pack(fill="x")
        sel_inner = tk.Frame(sel_card, bg=BG_CARD)
        sel_inner.pack(fill="x", padx=10, pady=8)

        # Game dropdown
        gf = tk.Frame(sel_inner, bg=BG_CARD)
        gf.pack(side="left", padx=(0, 16))
        tk.Label(gf, text="GAME", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        self.a_game_var = tk.StringVar()
        games = list(self.prices.keys())
        self.a_game_combo = ttk.Combobox(gf, textvariable=self.a_game_var,
                                          values=games, state="readonly",
                                          width=20, font=(FONT, 9))
        self.a_game_combo.pack()
        if games:
            self.a_game_combo.current(0)
        self.a_game_combo.bind("<<ComboboxSelected>>", self._on_a_game_change)

        # Rank dropdown
        rf = tk.Frame(sel_inner, bg=BG_CARD)
        rf.pack(side="left", padx=(0, 16))
        tk.Label(rf, text="RANK", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        self.a_rank_var = tk.StringVar()
        self.a_rank_combo = ttk.Combobox(rf, textvariable=self.a_rank_var,
                                          state="readonly", width=20,
                                          font=(FONT, 9))
        self.a_rank_combo.pack()
        self._on_a_game_change()

        # Calculate button
        NeonButton(sel_inner, ">> ANALYZE <<", self._run_analysis,
                   color=NEON_GREEN, width=160, height=32,
                   font_size=10).pack(side="right")

        # Results area (scrollable)
        result_container = tk.Frame(page, bg=BG_DARK)
        result_container.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        canvas = tk.Canvas(result_container, bg=BG_DARK, highlightthickness=0)
        scrollbar = tk.Scrollbar(result_container, orient="vertical",
                                  command=canvas.yview)
        self.a_result_frame = tk.Frame(canvas, bg=BG_DARK)
        self.a_result_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.a_result_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        def _scroll(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _scroll_linux(event):
            canvas.yview_scroll(-1 if event.num == 4 else 1, "units")

        canvas.bind_all("<MouseWheel>", _scroll)
        canvas.bind_all("<Button-4>", _scroll_linux)
        canvas.bind_all("<Button-5>", _scroll_linux)

        # Placeholder
        tk.Label(self.a_result_frame,
                 text="// Load data and run analysis to see results",
                 font=(FONT, 10), fg=TEXT_MUTED, bg=BG_DARK).pack(pady=60)

    def _on_a_game_change(self, event=None):
        game = self.a_game_var.get()
        ranks_data = self.prices.get(game, [])
        ranks = [r[0] if isinstance(r, (list, tuple)) else r for r in ranks_data]
        self.a_rank_combo["values"] = ranks
        if ranks:
            self.a_rank_combo.current(0)

    def _load_files(self):
        paths = filedialog.askopenfilenames(
            title="Select Market Data File(s)",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if not paths:
            return
        all_listings = []
        for path in paths:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    text = f.read()
                all_listings.extend(parse_market_data(text))
            except Exception as exc:
                messagebox.showerror("Error", f"Failed to read {path}:\n{exc}")
        self.loaded_listings = all_listings
        n = len(all_listings)
        self.file_status.configure(
            text=f"{n} listings loaded from {len(paths)} file(s)",
            fg=NEON_GREEN
        )
        self.status_label.configure(text="Data loaded", fg=NEON_GREEN)
        self.listings_count_label.configure(text=f"{n} listings")

    def _get_owner_cost(self, game, rank):
        ranks_data = self.prices.get(game, [])
        for item in ranks_data:
            if isinstance(item, (list, tuple)) and item[0] == rank:
                return item[1]
        return 0

    def _run_analysis(self):
        try:
            my_reviews = int(self.a_reviews.get())
            usd_rate = float(self.a_rate.get())
            target_profit = float(self.a_profit.get())
        except ValueError:
            messagebox.showerror("Input Error",
                                 "Please enter valid numbers.")
            return

        if usd_rate <= 0:
            messagebox.showerror("Input Error",
                                 "USD Rate must be greater than zero.")
            return

        game = self.a_game_var.get()
        rank = self.a_rank_var.get()
        if not game or not rank:
            messagebox.showerror("Input Error", "Select a game and rank.")
            return

        owner_cost = self._get_owner_cost(game, rank)
        filtered, stats = apply_smart_filter(self.loaded_listings, game, rank)
        comp_avg = (sum(l["reviews"] for l in filtered) / len(filtered)
                    if filtered else 0)
        result = calculate_price(owner_cost, target_profit, usd_rate,
                                 my_reviews, comp_avg)

        if filtered:
            prices_list = [l["price"] for l in filtered]
            mkt_min, mkt_max = min(prices_list), max(prices_list)
            mkt_avg = sum(prices_list) / len(prices_list)
        else:
            mkt_min = mkt_max = mkt_avg = 0

        closest = sorted(filtered,
                          key=lambda l: abs(l["price"] - result["suggested_usd"]))[:6]

        self._render_analysis(result, stats, mkt_min, mkt_max, mkt_avg,
                              closest, my_reviews, comp_avg, owner_cost,
                              target_profit, usd_rate, game, rank)

    def _render_analysis(self, result, stats, mkt_min, mkt_max, mkt_avg,
                         closest, my_reviews, comp_avg, owner_cost,
                         target_profit, usd_rate, game, rank):
        rf = self.a_result_frame
        for w in rf.winfo_children():
            w.destroy()

        # ── Title bar ──
        title_bar = tk.Frame(rf, bg=BG_DARK)
        title_bar.pack(fill="x", pady=(4, 8))
        tk.Label(title_bar,
                 text=f"ANALYSIS // {game.upper()} > {rank.upper()}",
                 font=(FONT, 11, "bold"), fg=NEON_CYAN, bg=BG_DARK).pack(
                     side="left")

        # ── Row 1: Big price + Stats boxes ──
        row1 = tk.Frame(rf, bg=BG_DARK)
        row1.pack(fill="x", pady=(0, 6))

        # Suggested Price (big card)
        price_card = GlowFrame(row1, glow_color=NEON_CYAN)
        price_card.pack(side="left", fill="both", expand=True, padx=(0, 6))
        pc_inner = tk.Frame(price_card, bg=BG_CARD)
        pc_inner.pack(fill="both", expand=True, padx=12, pady=10)
        tk.Label(pc_inner, text="SUGGESTED PRICE",
                 font=(FONT, 8, "bold"), fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        tk.Label(pc_inner,
                 text=f"${result['suggested_usd']:.2f}",
                 font=(FONT, 28, "bold"), fg=NEON_CYAN, bg=BG_CARD).pack(anchor="w")
        tk.Label(pc_inner,
                 text=f"= {result['suggested_egp']:.0f} EGP",
                 font=(FONT, 12), fg=NEON_PINK, bg=BG_CARD).pack(anchor="w")

        # Stats column
        stats_col = tk.Frame(row1, bg=BG_DARK)
        stats_col.pack(side="left", fill="y")

        for label, value, color in [
            ("YOUR PROFIT", f"{result['your_profit_egp']:.0f} EGP", NEON_GREEN),
            ("MARKET AVG", f"${mkt_avg:.2f}", NEON_ORANGE),
            ("FILTERED", f"{stats['clean']}/{stats['total']}", NEON_PURPLE),
        ]:
            sb = GlowFrame(stats_col, glow_color=color)
            sb.pack(fill="x", pady=(0, 4))
            inner = tk.Frame(sb, bg=BG_CARD)
            inner.pack(fill="x", padx=8, pady=6)
            tk.Label(inner, text=label, font=(FONT, 7, "bold"),
                     fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
            tk.Label(inner, text=value, font=(FONT, 12, "bold"),
                     fg=color, bg=BG_CARD).pack(anchor="w")

        # ── Row 2: Filter + Reputation banners ──
        banner_row = tk.Frame(rf, bg=BG_DARK)
        banner_row.pack(fill="x", pady=(0, 6))

        # Smart Filter
        filt_card = GlowFrame(banner_row, glow_color=NEON_PURPLE)
        filt_card.pack(side="left", fill="x", expand=True, padx=(0, 6))
        fi = tk.Frame(filt_card, bg=BG_CARD)
        fi.pack(fill="x", padx=10, pady=6)
        tk.Label(fi, text="SMART FILTER", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")

        filter_flow = tk.Frame(fi, bg=BG_CARD)
        filter_flow.pack(fill="x", pady=(2, 0))
        for txt, col in [(f"{stats['total']} found", TEXT_BRIGHT),
                         (">>", TEXT_MUTED),
                         (f"{stats['noise']} noise", NEON_RED),
                         (">>", TEXT_MUTED),
                         (f"{stats['clean']} clean", NEON_GREEN)]:
            tk.Label(filter_flow, text=txt, font=(FONT, 9, "bold"),
                     fg=col, bg=BG_CARD).pack(side="left", padx=2)

        # Reputation
        bonus_pct = result["bonus"] * 100
        rep_color = NEON_GREEN if bonus_pct >= 0 else NEON_RED
        rep_text = f"+{bonus_pct:.1f}%" if bonus_pct >= 0 else f"{bonus_pct:.1f}%"

        rep_card = GlowFrame(banner_row, glow_color=rep_color)
        rep_card.pack(side="left", fill="x", expand=True)
        ri = tk.Frame(rep_card, bg=BG_CARD)
        ri.pack(fill="x", padx=10, pady=6)
        tk.Label(ri, text="REPUTATION BONUS", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        rep_row = tk.Frame(ri, bg=BG_CARD)
        rep_row.pack(fill="x", pady=(2, 0))
        tk.Label(rep_row,
                 text=f"You: {my_reviews}  vs  Avg: {comp_avg:.0f}",
                 font=(FONT, 9), fg=TEXT_BRIGHT, bg=BG_CARD).pack(side="left")
        tk.Label(rep_row, text=f"  {rep_text}",
                 font=(FONT, 11, "bold"), fg=rep_color, bg=BG_CARD).pack(
                     side="left")

        # ── Row 3: Breakdown ──
        bd_card = GlowFrame(rf, glow_color=BORDER_GLOW)
        bd_card.pack(fill="x", pady=(0, 6))
        bd_inner = tk.Frame(bd_card, bg=BG_CARD)
        bd_inner.pack(fill="x", padx=10, pady=8)
        tk.Label(bd_inner, text="FEE BREAKDOWN", font=(FONT, 8, "bold"),
                 fg=NEON_ORANGE, bg=BG_CARD).pack(anchor="w", pady=(0, 4))

        breakdown = [
            ("Sale Price", f"${result['sale_price']:.2f}", TEXT_BRIGHT),
            ("Site Fee (10%)", f"-${result['site_fee']:.2f}", NEON_RED),
            ("Withdraw Fee (12%)", f"-${result['withdraw_fee']:.2f}", NEON_RED),
            ("Owner Cost", f"{owner_cost:.0f} EGP", TEXT_DIM),
            ("You Receive",
             f"${result['you_receive_usd']:.2f} = {result['you_receive_egp']:.0f} EGP",
             NEON_CYAN),
            ("Pay Owner", f"{result['pay_owner_egp']:.0f} EGP", NEON_PINK),
            ("Your Profit", f"{result['your_profit_egp']:.0f} EGP", NEON_GREEN),
        ]
        for label, value, color in breakdown:
            row = tk.Frame(bd_inner, bg=BG_CARD)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label, font=(FONT, 9), fg=TEXT_DIM,
                     bg=BG_CARD).pack(side="left")
            tk.Label(row, text=value, font=(FONT, 9, "bold"), fg=color,
                     bg=BG_CARD).pack(side="right")

        # ── Row 4: Market Stats + Target ──
        mkt_row = tk.Frame(rf, bg=BG_DARK)
        mkt_row.pack(fill="x", pady=(0, 6))

        mkt_card = GlowFrame(mkt_row, glow_color=NEON_ORANGE)
        mkt_card.pack(side="left", fill="x", expand=True, padx=(0, 6))
        mi = tk.Frame(mkt_card, bg=BG_CARD)
        mi.pack(fill="x", padx=10, pady=8)
        tk.Label(mi, text="MARKET STATS", font=(FONT, 8, "bold"),
                 fg=NEON_ORANGE, bg=BG_CARD).pack(anchor="w", pady=(0, 4))

        mkt_stats_row = tk.Frame(mi, bg=BG_CARD)
        mkt_stats_row.pack(fill="x")
        for lbl, val in [("MIN", f"${mkt_min:.2f}"),
                         ("MAX", f"${mkt_max:.2f}"),
                         ("AVG", f"${mkt_avg:.2f}")]:
            sf = tk.Frame(mkt_stats_row, bg=BG_CARD)
            sf.pack(side="left", padx=(0, 20))
            tk.Label(sf, text=lbl, font=(FONT, 7, "bold"),
                     fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
            tk.Label(sf, text=val, font=(FONT, 12, "bold"),
                     fg=TEXT_BRIGHT, bg=BG_CARD).pack(anchor="w")

        # Target
        tgt_card = GlowFrame(mkt_row, glow_color=NEON_PINK)
        tgt_card.pack(side="left", fill="x", expand=True)
        ti = tk.Frame(tgt_card, bg=BG_CARD)
        ti.pack(fill="x", padx=10, pady=8)
        tk.Label(ti, text="TARGET PROFIT", font=(FONT, 8, "bold"),
                 fg=NEON_PINK, bg=BG_CARD).pack(anchor="w")
        tk.Label(ti, text=f"To earn {target_profit:.0f} EGP",
                 font=(FONT, 9), fg=TEXT_BRIGHT, bg=BG_CARD).pack(anchor="w")
        tk.Label(ti, text=f"Sell at ${result['required_usd']:.2f}",
                 font=(FONT, 14, "bold"), fg=NEON_PINK, bg=BG_CARD).pack(anchor="w")

        # ── Row 5: Competitors table ──
        comp_card = GlowFrame(rf, glow_color=NEON_CYAN)
        comp_card.pack(fill="x", pady=(0, 6))
        ci = tk.Frame(comp_card, bg=BG_CARD)
        ci.pack(fill="x", padx=10, pady=8)
        tk.Label(ci, text="CLOSEST COMPETITORS", font=(FONT, 8, "bold"),
                 fg=NEON_CYAN, bg=BG_CARD).pack(anchor="w", pady=(0, 6))

        if closest:
            # Header
            hdr = tk.Frame(ci, bg=BG_CARD)
            hdr.pack(fill="x")
            for col, w in [("#", 3), ("Seller", 16), ("Price", 10),
                           ("Reviews", 10), ("Platform", 10)]:
                tk.Label(hdr, text=col, font=(FONT, 8, "bold"),
                         fg=NEON_CYAN, bg=BG_CARD, width=w,
                         anchor="w").pack(side="left")

            tk.Frame(ci, bg=BORDER_GLOW, height=1).pack(fill="x", pady=2)

            for i, comp in enumerate(closest, 1):
                row = tk.Frame(ci, bg=BG_CARD)
                row.pack(fill="x", pady=1)
                tk.Label(row, text=str(i), font=(FONT, 8),
                         fg=TEXT_MUTED, bg=BG_CARD, width=3,
                         anchor="w").pack(side="left")
                tk.Label(row, text=comp["seller"][:16], font=(FONT, 8),
                         fg=TEXT_BRIGHT, bg=BG_CARD, width=16,
                         anchor="w").pack(side="left")
                # Color price based on comparison
                p_color = (NEON_GREEN if comp["price"] < result["suggested_usd"]
                           else NEON_RED)
                tk.Label(row, text=f"${comp['price']:.2f}", font=(FONT, 8, "bold"),
                         fg=p_color, bg=BG_CARD, width=10,
                         anchor="w").pack(side="left")
                tk.Label(row, text=str(comp["reviews"]), font=(FONT, 8),
                         fg=TEXT_BRIGHT, bg=BG_CARD, width=10,
                         anchor="w").pack(side="left")
                tk.Label(row, text=comp["platform"], font=(FONT, 8),
                         fg=TEXT_DIM, bg=BG_CARD, width=10,
                         anchor="w").pack(side="left")
        else:
            tk.Label(ci, text="// no competitor data available",
                     font=(FONT, 9), fg=TEXT_MUTED, bg=BG_CARD).pack(pady=4)

        # ── Tip ──
        tip = tk.Label(rf,
                       text="TIP: Undercut the suggested price by $0.10-$0.50 "
                            "for faster sales. Go above for max profit.",
                       font=(FONT, 8), fg=TEXT_MUTED, bg=BG_DARK,
                       wraplength=600, justify="left")
        tip.pack(fill="x", pady=(4, 8))

    # ══════════════════════════════════════════════════════════════════════════
    #  PAGE 2: Boost Calculator
    # ══════════════════════════════════════════════════════════════════════════

    def _build_boost_page(self):
        page = tk.Frame(self.content, bg=BG_DARK)
        self.pages["boost"] = page

        # Header
        header = tk.Frame(page, bg=BG_DARK)
        header.pack(fill="x", padx=16, pady=(12, 8))
        tk.Label(header, text="BOOST CALCULATOR", font=(FONT, 18, "bold"),
                 fg=NEON_GREEN, bg=BG_DARK).pack(side="left")
        tk.Label(header, text="// service profit estimator",
                 font=(FONT, 9), fg=TEXT_MUTED, bg=BG_DARK).pack(
                     side="left", padx=(10, 0), pady=(6, 0))

        # Input row
        inp_card = GlowFrame(page, glow_color=NEON_GREEN)
        inp_card.pack(fill="x", padx=16, pady=(0, 8))
        inp_inner = tk.Frame(inp_card, bg=BG_CARD)
        inp_inner.pack(fill="x", padx=12, pady=10)

        for label_text, default, attr_name in [
            ("Target Profit (EGP)", "100", "b_target"),
            ("USD Rate (EGP)", "50.0", "b_rate"),
        ]:
            f = tk.Frame(inp_inner, bg=BG_CARD)
            f.pack(side="left", padx=(0, 20))
            tk.Label(f, text=label_text, font=(FONT, 8, "bold"),
                     fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
            e = tk.Entry(f, width=12, font=(FONT, 10), bg=BG_INPUT,
                         fg=TEXT_BRIGHT, insertbackground=TEXT_BRIGHT,
                         relief="flat", bd=3, highlightbackground=BORDER_GLOW,
                         highlightthickness=1)
            e.insert(0, default)
            e.pack()
            setattr(self, attr_name, e)

        NeonButton(inp_inner, "CALCULATE", self._calc_boost,
                   color=NEON_GREEN, width=140, height=32,
                   font_size=10).pack(side="right")

        # Results area
        self.b_result_frame = tk.Frame(page, bg=BG_DARK)
        self.b_result_frame.pack(fill="both", expand=True, padx=16)

    def _calc_boost(self):
        try:
            target = float(self.b_target.get())
            rate = float(self.b_rate.get())
        except ValueError:
            messagebox.showerror("Input Error",
                                 "Enter valid numbers.")
            return

        if rate <= 0:
            messagebox.showerror("Input Error",
                                 "USD Rate must be greater than zero.")
            return

        for w in self.b_result_frame.winfo_children():
            w.destroy()

        card = GlowFrame(self.b_result_frame, glow_color=NEON_GREEN)
        card.pack(fill="both", expand=True, pady=4)
        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="both", expand=True, padx=12, pady=10)

        tk.Label(inner, text="PROFIT COMPARISON TABLE",
                 font=(FONT, 11, "bold"), fg=NEON_GREEN,
                 bg=BG_CARD).pack(anchor="w", pady=(0, 8))

        # Header
        hdr = tk.Frame(inner, bg=BG_CARD)
        hdr.pack(fill="x")
        for col, w in [("Charge", 12), ("USD", 10), ("After Fees", 14),
                       ("Profit", 12), ("Status", 10)]:
            tk.Label(hdr, text=col, font=(FONT, 9, "bold"),
                     fg=NEON_GREEN, bg=BG_CARD, width=w,
                     anchor="w").pack(side="left")

        tk.Frame(inner, bg=BORDER_GLOW, height=1).pack(fill="x", pady=4)

        amounts = [100, 150, 200, 250, 300, 400, 500]
        for egp in amounts:
            usd = egp / rate
            after_fees_usd = usd * 0.90 * 0.88
            after_fees_egp = after_fees_usd * rate
            profit = after_fees_egp
            meets_target = profit >= target

            row = tk.Frame(inner, bg=BG_CARD)
            row.pack(fill="x", pady=2)

            profit_color = NEON_GREEN if meets_target else TEXT_BRIGHT
            status_text = "OK" if meets_target else "--"
            status_color = NEON_GREEN if meets_target else TEXT_MUTED

            tk.Label(row, text=f"{egp} EGP", font=(FONT, 9),
                     fg=TEXT_BRIGHT, bg=BG_CARD, width=12,
                     anchor="w").pack(side="left")
            tk.Label(row, text=f"${usd:.2f}", font=(FONT, 9),
                     fg=TEXT_DIM, bg=BG_CARD, width=10,
                     anchor="w").pack(side="left")
            tk.Label(row, text=f"{after_fees_egp:.0f} EGP",
                     font=(FONT, 9), fg=TEXT_BRIGHT, bg=BG_CARD,
                     width=14, anchor="w").pack(side="left")
            tk.Label(row, text=f"{profit:.0f} EGP",
                     font=(FONT, 9, "bold"), fg=profit_color,
                     bg=BG_CARD, width=12, anchor="w").pack(side="left")
            tk.Label(row, text=status_text, font=(FONT, 9, "bold"),
                     fg=status_color, bg=BG_CARD, width=10,
                     anchor="w").pack(side="left")

        # Summary
        tk.Frame(inner, bg=BORDER_GLOW, height=1).pack(fill="x", pady=6)
        min_charge = None
        for egp in amounts:
            usd = egp / rate
            profit = usd * 0.90 * 0.88 * rate
            if profit >= target:
                min_charge = egp
                break
        if min_charge:
            tk.Label(inner,
                     text=f">> Minimum charge to hit {target:.0f} EGP profit: "
                          f"{min_charge} EGP",
                     font=(FONT, 10, "bold"), fg=NEON_GREEN,
                     bg=BG_CARD).pack(anchor="w")
        else:
            tk.Label(inner,
                     text=f">> Target {target:.0f} EGP not reachable "
                          f"with listed amounts",
                     font=(FONT, 10, "bold"), fg=NEON_RED,
                     bg=BG_CARD).pack(anchor="w")

    # ══════════════════════════════════════════════════════════════════════════
    #  PAGE 3: Price Database
    # ══════════════════════════════════════════════════════════════════════════

    def _build_database_page(self):
        page = tk.Frame(self.content, bg=BG_DARK)
        self.pages["database"] = page

        # Header
        header = tk.Frame(page, bg=BG_DARK)
        header.pack(fill="x", padx=16, pady=(12, 8))
        tk.Label(header, text="PRICE DATABASE", font=(FONT, 18, "bold"),
                 fg=NEON_ORANGE, bg=BG_DARK).pack(side="left")
        tk.Label(header, text="// owner cost management",
                 font=(FONT, 9), fg=TEXT_MUTED, bg=BG_DARK).pack(
                     side="left", padx=(10, 0), pady=(6, 0))

        NeonButton(header, "SAVE ALL", self._save_db,
                   color=NEON_ORANGE, width=120, height=30,
                   font_size=9).pack(side="right")

        # Scrollable area
        canvas = tk.Canvas(page, bg=BG_DARK, highlightthickness=0)
        scrollbar = tk.Scrollbar(page, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=BG_DARK)
        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True, padx=16, pady=(0, 8))

        self.db_entries = {}

        for game, ranks_data in self.prices.items():
            icon = GAME_ICONS.get(game, "?")
            card = GlowFrame(scroll_frame, glow_color=NEON_ORANGE)
            card.pack(fill="x", pady=4)
            inner = tk.Frame(card, bg=BG_CARD)
            inner.pack(fill="x", padx=10, pady=8)

            tk.Label(inner, text=f"{icon} {game.upper()}",
                     font=(FONT, 11, "bold"), fg=NEON_ORANGE,
                     bg=BG_CARD).pack(anchor="w", pady=(0, 6))

            # Grid layout for ranks
            grid = tk.Frame(inner, bg=BG_CARD)
            grid.pack(fill="x")

            for i, item in enumerate(ranks_data):
                if isinstance(item, (list, tuple)):
                    rank_name, cost = item[0], item[1]
                else:
                    rank_name, cost = item, 0

                col = i % 3
                row_idx = i // 3

                cell = tk.Frame(grid, bg=BG_CARD)
                cell.grid(row=row_idx, column=col, padx=4, pady=2, sticky="ew")
                grid.columnconfigure(col, weight=1)

                tk.Label(cell, text=rank_name, font=(FONT, 8),
                         fg=TEXT_DIM, bg=BG_CARD, anchor="w").pack(
                             side="left", fill="x", expand=True)
                e = tk.Entry(cell, width=7, font=(FONT, 9), bg=BG_INPUT,
                             fg=TEXT_BRIGHT, insertbackground=TEXT_BRIGHT,
                             relief="flat", bd=2,
                             highlightbackground=BORDER_GLOW,
                             highlightthickness=1)
                e.insert(0, str(int(cost) if cost == int(cost) else cost))
                e.pack(side="right")
                self.db_entries[(game, rank_name)] = e

    def _save_db(self):
        for game in self.prices:
            new_ranks = []
            ranks_data = self.prices[game]
            for item in ranks_data:
                if isinstance(item, (list, tuple)):
                    rank_name = item[0]
                else:
                    rank_name = item

                entry = self.db_entries.get((game, rank_name))
                if entry:
                    try:
                        val = float(entry.get())
                    except ValueError:
                        messagebox.showerror("Error",
                                             f"Invalid value for {game} - {rank_name}")
                        return
                    new_ranks.append([rank_name, val])
                else:
                    new_ranks.append([rank_name, 0])
            self.prices[game] = new_ranks

        save_prices(self.prices)
        self._on_a_game_change()
        messagebox.showinfo("Saved", "Price database updated!")

    # ══════════════════════════════════════════════════════════════════════════
    #  PAGE 4: Quick Estimate (NEW — not in V1)
    # ══════════════════════════════════════════════════════════════════════════

    def _build_quick_page(self):
        page = tk.Frame(self.content, bg=BG_DARK)
        self.pages["quick"] = page

        # Header
        header = tk.Frame(page, bg=BG_DARK)
        header.pack(fill="x", padx=16, pady=(12, 8))
        tk.Label(header, text="QUICK ESTIMATE", font=(FONT, 18, "bold"),
                 fg=NEON_PURPLE, bg=BG_DARK).pack(side="left")
        tk.Label(header, text="// instant price lookup",
                 font=(FONT, 9), fg=TEXT_MUTED, bg=BG_DARK).pack(
                     side="left", padx=(10, 0), pady=(6, 0))

        # Description
        tk.Label(page,
                 text="Get a quick price estimate without loading market data. "
                      "Uses owner cost + target profit formula only.",
                 font=(FONT, 9), fg=TEXT_DIM, bg=BG_DARK,
                 wraplength=600, justify="left").pack(
                     anchor="w", padx=16, pady=(0, 10))

        # Input card
        inp_card = GlowFrame(page, glow_color=NEON_PURPLE)
        inp_card.pack(fill="x", padx=16, pady=(0, 10))
        inp_inner = tk.Frame(inp_card, bg=BG_CARD)
        inp_inner.pack(fill="x", padx=12, pady=10)

        # Game
        gf = tk.Frame(inp_inner, bg=BG_CARD)
        gf.pack(side="left", padx=(0, 12))
        tk.Label(gf, text="GAME", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        self.q_game_var = tk.StringVar()
        self.q_game_combo = ttk.Combobox(gf, textvariable=self.q_game_var,
                                          values=list(self.prices.keys()),
                                          state="readonly", width=18,
                                          font=(FONT, 9))
        self.q_game_combo.pack()
        if self.prices:
            self.q_game_combo.current(0)
        self.q_game_combo.bind("<<ComboboxSelected>>", self._on_q_game_change)

        # Rank
        rkf = tk.Frame(inp_inner, bg=BG_CARD)
        rkf.pack(side="left", padx=(0, 12))
        tk.Label(rkf, text="RANK", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        self.q_rank_var = tk.StringVar()
        self.q_rank_combo = ttk.Combobox(rkf, textvariable=self.q_rank_var,
                                          state="readonly", width=18,
                                          font=(FONT, 9))
        self.q_rank_combo.pack()
        self._on_q_game_change()

        # USD Rate
        rf = tk.Frame(inp_inner, bg=BG_CARD)
        rf.pack(side="left", padx=(0, 12))
        tk.Label(rf, text="USD RATE", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        self.q_rate = tk.Entry(rf, width=8, font=(FONT, 9), bg=BG_INPUT,
                               fg=TEXT_BRIGHT, insertbackground=TEXT_BRIGHT,
                               relief="flat", bd=3,
                               highlightbackground=BORDER_GLOW,
                               highlightthickness=1)
        self.q_rate.insert(0, "50.0")
        self.q_rate.pack()

        # Profit
        pf = tk.Frame(inp_inner, bg=BG_CARD)
        pf.pack(side="left", padx=(0, 12))
        tk.Label(pf, text="PROFIT EGP", font=(FONT, 7, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w")
        self.q_profit = tk.Entry(pf, width=8, font=(FONT, 9), bg=BG_INPUT,
                                  fg=TEXT_BRIGHT, insertbackground=TEXT_BRIGHT,
                                  relief="flat", bd=3,
                                  highlightbackground=BORDER_GLOW,
                                  highlightthickness=1)
        self.q_profit.insert(0, "100")
        self.q_profit.pack()

        # Result area
        self.q_result_frame = tk.Frame(page, bg=BG_DARK)
        self.q_result_frame.pack(fill="both", expand=True, padx=16)

        # Auto-calculate on game/rank change
        self.q_game_combo.bind("<<ComboboxSelected>>",
                               lambda e: [self._on_q_game_change(e),
                                          self._quick_calc()])
        self.q_rank_combo.bind("<<ComboboxSelected>>",
                               lambda e: self._quick_calc())

        # All-ranks table
        self._build_all_ranks_table()

    def _on_q_game_change(self, event=None):
        game = self.q_game_var.get()
        ranks_data = self.prices.get(game, [])
        ranks = [r[0] if isinstance(r, (list, tuple)) else r for r in ranks_data]
        self.q_rank_combo["values"] = ranks
        if ranks:
            self.q_rank_combo.current(0)

    def _build_all_ranks_table(self):
        """Show all ranks for current game with estimated prices."""
        for w in self.q_result_frame.winfo_children():
            w.destroy()

        try:
            rate = float(self.q_rate.get())
            profit = float(self.q_profit.get())
        except ValueError:
            return

        if rate <= 0:
            return

        card = GlowFrame(self.q_result_frame, glow_color=NEON_PURPLE)
        card.pack(fill="both", expand=True, pady=4)
        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="both", expand=True, padx=12, pady=10)

        tk.Label(inner, text="ALL GAMES QUICK REFERENCE",
                 font=(FONT, 11, "bold"), fg=NEON_PURPLE,
                 bg=BG_CARD).pack(anchor="w", pady=(0, 8))

        for game, ranks_data in self.prices.items():
            icon = GAME_ICONS.get(game, "?")
            gf = tk.Frame(inner, bg=BG_CARD)
            gf.pack(fill="x", pady=(4, 2))
            tk.Label(gf, text=f"{icon} {game}", font=(FONT, 9, "bold"),
                     fg=NEON_ORANGE, bg=BG_CARD).pack(anchor="w")

            for item in ranks_data:
                if isinstance(item, (list, tuple)):
                    rank_name, cost = item[0], item[1]
                else:
                    rank_name, cost = item, 0

                req_usd = (cost + profit) / (0.90 * 0.88 * rate)
                row = tk.Frame(gf, bg=BG_CARD)
                row.pack(fill="x", padx=(16, 0), pady=1)
                tk.Label(row, text=rank_name, font=(FONT, 8),
                         fg=TEXT_DIM, bg=BG_CARD, width=22,
                         anchor="w").pack(side="left")
                tk.Label(row, text=f"Cost: {cost:.0f} EGP",
                         font=(FONT, 8), fg=TEXT_MUTED, bg=BG_CARD,
                         width=14, anchor="w").pack(side="left")
                tk.Label(row, text=f"Sell: ${req_usd:.2f}",
                         font=(FONT, 8, "bold"), fg=NEON_CYAN,
                         bg=BG_CARD, width=12, anchor="w").pack(side="left")

            tk.Frame(gf, bg=BORDER_GLOW, height=1).pack(fill="x", pady=4)

    def _quick_calc(self):
        self._build_all_ranks_table()


# ─── Entry point ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = KPricerV2()

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TCombobox",
                     fieldbackground=BG_INPUT,
                     background=BG_INPUT,
                     foreground=TEXT_BRIGHT,
                     arrowcolor=NEON_CYAN,
                     bordercolor=BORDER_GLOW,
                     lightcolor=BORDER_GLOW,
                     darkcolor=BORDER_GLOW)
    style.map("TCombobox",
              fieldbackground=[("readonly", BG_INPUT)],
              foreground=[("readonly", TEXT_BRIGHT)])

    app.mainloop()
