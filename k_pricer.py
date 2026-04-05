#!/usr/bin/env python3
"""
K-Pricer - Rocket League / Gaming Account Pricing Calculator
Helps sellers on Eldorado.gg calculate the best listing price based on market data.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import re
import json
import os

# ─── Color Palette ──────────────────────────────────────────────────────────────
BG          = "#0d0d1a"
CARD_BG     = "#13132b"
INPUT_BG    = "#1a1a35"
ACCENT      = "#f5a623"
GREEN       = "#2ecc71"
RED         = "#e74c3c"
BLUE        = "#3498db"
TEXT_WHITE  = "#f0f0f0"
TEXT_GREY   = "#8888aa"
BORDER      = "#2a2a50"
FONT_FAMILY = "Consolas"

# ─── Default Owner Costs (EGP) ─────────────────────────────────────────────────
DEFAULT_PRICES = {
    "Rocket League": {
        "Ranked Ready":   115,
        "Bronze":         140,
        "Silver":         145,
        "Gold":           150,
        "Platinum":       170,
        "Diamond":        200,
        "Champion":       260,
        "Grand Champion": 425,
        "SSL":            850,
    },
    "Overwatch": {
        "20 Wins":         95,
        "Silver":         200,
        "Gold":           200,
        "Platinum":       230,
        "Diamond":        350,
        "Master":         600,
        "GM":            1300,
        "Bronze 1 Role":  200,
        "Bronze 3 Roles": 450,
    },
    "Apex Legends": {
        "Ranked Ready Rookie":  230,
        "Ranked Ready Bronze":  230,
        "Ranked Ready Silver":  230,
        "Gold Level 23+":       300,
        "Platinum Level 23+":   400,
        "Diamond Level 35+":    600,
        "Master Level 50+":    1100,
    },
    "Marvel Rivals": {
        "Level 15":   180,
        "Silver":     250,
        "Gold":       300,
        "Platinum":   380,
        "Diamond":    530,
        "GM":         800,
        "Celestial": 1500,
    },
    "Rainbow Six Siege": {
        "Level 50": 475,
    },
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
        "20 Wins": {
            "must_have": [],
            "must_not": ["silver", "gold", "platinum", "diamond", "master",
                         "gm", "grandmaster", "bronze"],
            "price_range": (1, 15),
        },
        "Silver": {
            "must_have": ["silver"],
            "must_not": ["gold", "platinum", "diamond", "master", "gm", "grandmaster"],
            "price_range": (2, 25),
        },
        "Gold": {
            "must_have": ["gold"],
            "must_not": ["platinum", "diamond", "master", "gm", "grandmaster"],
            "price_range": (2, 30),
        },
        "Platinum": {
            "must_have": ["platinum"],
            "must_not": ["diamond", "master", "gm", "grandmaster"],
            "price_range": (3, 35),
        },
        "Diamond": {
            "must_have": ["diamond"],
            "must_not": ["master", "gm", "grandmaster"],
            "price_range": (5, 50),
        },
        "Master": {
            "must_have": ["master"],
            "must_not": ["gm", "grandmaster"],
            "price_range": (8, 80),
        },
        "GM": {
            "must_have": ["gm"],
            "must_not": [],
            "price_range": (15, 150),
        },
        "Bronze 1 Role": {
            "must_have": ["bronze", "1 role"],
            "must_not": ["3 role"],
            "price_range": (2, 25),
        },
        "Bronze 3 Roles": {
            "must_have": ["bronze", "3 role"],
            "must_not": [],
            "price_range": (5, 50),
        },
    },
    "Apex Legends": {
        "Ranked Ready Rookie": {
            "must_have": ["rookie"],
            "must_not": ["bronze", "silver", "gold", "platinum", "diamond", "master"],
            "price_range": (1, 20),
        },
        "Ranked Ready Bronze": {
            "must_have": ["bronze"],
            "must_not": ["silver", "gold", "platinum", "diamond", "master"],
            "price_range": (1, 20),
        },
        "Ranked Ready Silver": {
            "must_have": ["silver"],
            "must_not": ["gold", "platinum", "diamond", "master"],
            "price_range": (1, 25),
        },
        "Gold Level 23+": {
            "must_have": ["gold"],
            "must_not": ["platinum", "diamond", "master"],
            "price_range": (3, 35),
        },
        "Platinum Level 23+": {
            "must_have": ["platinum"],
            "must_not": ["diamond", "master"],
            "price_range": (5, 50),
        },
        "Diamond Level 35+": {
            "must_have": ["diamond"],
            "must_not": ["master"],
            "price_range": (8, 70),
        },
        "Master Level 50+": {
            "must_have": ["master"],
            "must_not": [],
            "price_range": (15, 130),
        },
    },
    "Marvel Rivals": {
        "Level 15": {
            "must_have": [],
            "must_not": ["silver", "gold", "platinum", "diamond", "gm",
                         "grandmaster", "celestial"],
            "price_range": (1, 20),
        },
        "Silver": {
            "must_have": ["silver"],
            "must_not": ["gold", "platinum", "diamond", "gm", "grandmaster", "celestial"],
            "price_range": (2, 30),
        },
        "Gold": {
            "must_have": ["gold"],
            "must_not": ["platinum", "diamond", "gm", "grandmaster", "celestial"],
            "price_range": (3, 40),
        },
        "Platinum": {
            "must_have": ["platinum"],
            "must_not": ["diamond", "gm", "grandmaster", "celestial"],
            "price_range": (5, 50),
        },
        "Diamond": {
            "must_have": ["diamond"],
            "must_not": ["gm", "grandmaster", "celestial"],
            "price_range": (7, 65),
        },
        "GM": {
            "must_have": ["gm"],
            "must_not": ["celestial"],
            "price_range": (10, 100),
        },
        "Celestial": {
            "must_have": ["celestial"],
            "must_not": [],
            "price_range": (20, 180),
        },
    },
    "Rainbow Six Siege": {
        "Level 50": {
            "must_have": [],
            "must_not": [],
            "price_range": (5, 60),
        },
    },
}

# ─── Prices persistence path ────────────────────────────────────────────────────
PRICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.json")


def load_prices():
    """Load saved prices from JSON, falling back to defaults."""
    if os.path.exists(PRICES_FILE):
        try:
            with open(PRICES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return {g: dict(ranks) for g, ranks in DEFAULT_PRICES.items()}


def save_prices(prices):
    """Save prices dict to JSON."""
    with open(PRICES_FILE, "w", encoding="utf-8") as f:
        json.dump(prices, f, indent=2, ensure_ascii=False)


# ─── Market data parser ─────────────────────────────────────────────────────────

def parse_market_data(text):
    """Parse market data from text into list of listing dicts."""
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
    """Filter listings using smart filter rules. Returns (filtered, stats)."""
    filt = SMART_FILTERS.get(game, {}).get(rank)
    total = len(listings)

    if not filt:
        # No filter defined — just return all with price-range fallback
        return listings, {"total": total, "noise": 0, "clean": total}

    must_have = filt["must_have"]
    must_not = filt["must_not"]
    pmin, pmax = filt["price_range"]

    filtered = []
    for lst in listings:
        name_lower = lst["name"].lower()
        price = lst["price"]

        # Price range check
        if price < pmin or price > pmax:
            continue

        # Must-have keywords
        if must_have and not all(kw in name_lower for kw in must_have):
            continue

        # Must-not keywords
        if any(kw in name_lower for kw in must_not):
            continue

        filtered.append(lst)

    # Fallback: if less than 3 results, use price-only filter
    if len(filtered) < 3:
        filtered = [l for l in listings if pmin <= l["price"] <= pmax]

    noise = total - len(filtered)
    return filtered, {"total": total, "noise": noise, "clean": len(filtered)}


def calculate_price(owner_cost_egp, target_profit_egp, usd_rate, my_reviews,
                    competitor_avg_reviews):
    """Calculate suggested USD price with reputation bonus."""
    required_usd = (owner_cost_egp + target_profit_egp) / (0.90 * 0.88 * usd_rate)

    # Reputation bonus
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


# ─── Styled widget helpers ──────────────────────────────────────────────────────

def make_label(parent, text, size=10, color=TEXT_WHITE, anchor="w", **kw):
    lbl = tk.Label(parent, text=text, font=(FONT_FAMILY, size),
                   fg=color, bg=parent["bg"], anchor=anchor, **kw)
    return lbl


def make_entry(parent, width=12, **kw):
    e = tk.Entry(parent, width=width, font=(FONT_FAMILY, 10),
                 bg=INPUT_BG, fg=TEXT_WHITE, insertbackground=TEXT_WHITE,
                 relief="flat", bd=4, highlightbackground=BORDER,
                 highlightthickness=1, **kw)
    return e


def make_button(parent, text, command, bg_color=ACCENT, fg_color="#000000",
                width=20, size=10):
    btn = tk.Button(parent, text=text, command=command,
                    font=(FONT_FAMILY, size, "bold"),
                    bg=bg_color, fg=fg_color, activebackground=bg_color,
                    activeforeground=fg_color, relief="flat", bd=0,
                    cursor="hand2", width=width, pady=4)
    return btn


def make_card(parent, **kw):
    f = tk.Frame(parent, bg=CARD_BG, highlightbackground=BORDER,
                 highlightthickness=1, **kw)
    return f


# ─── Main Application ───────────────────────────────────────────────────────────

class KPricerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("K-Pricer")
        self.geometry("920x700")
        self.minsize(820, 600)
        self.configure(bg=BG)

        self.prices = load_prices()
        self.loaded_listings = []

        # ── Tab bar ──
        self.tab_bar = tk.Frame(self, bg=BG)
        self.tab_bar.pack(fill="x", padx=10, pady=(8, 0))

        self.tabs = {}
        self.tab_buttons = {}
        tab_names = ["Sell Accounts", "Boosting", "Prices"]
        for name in tab_names:
            btn = tk.Button(self.tab_bar, text=name, font=(FONT_FAMILY, 11, "bold"),
                            bg=CARD_BG, fg=TEXT_GREY, relief="flat", bd=0,
                            cursor="hand2", padx=16, pady=6,
                            command=lambda n=name: self.switch_tab(n))
            btn.pack(side="left", padx=(0, 4))
            self.tab_buttons[name] = btn

        # Container for tab content
        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True, padx=10, pady=8)

        self._build_sell_tab()
        self._build_boosting_tab()
        self._build_prices_tab()

        self.switch_tab("Sell Accounts")

    # ── Tab switching ──

    def switch_tab(self, name):
        for n, frame in self.tabs.items():
            frame.pack_forget()
            self.tab_buttons[n].configure(bg=CARD_BG, fg=TEXT_GREY)
        self.tabs[name].pack(fill="both", expand=True)
        self.tab_buttons[name].configure(bg=ACCENT, fg="#000000")

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB 1: Sell Accounts
    # ══════════════════════════════════════════════════════════════════════════

    def _build_sell_tab(self):
        tab = tk.Frame(self.container, bg=BG)
        self.tabs["Sell Accounts"] = tab

        # Left / Right panes
        left = tk.Frame(tab, bg=BG, width=320)
        left.pack(side="left", fill="y", padx=(0, 6))
        left.pack_propagate(False)

        right = tk.Frame(tab, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        # ── Left panel ──

        # Load file card
        card_file = make_card(left)
        card_file.pack(fill="x", pady=(0, 6))
        make_label(card_file, "Market Data", size=11, color=ACCENT).pack(
            anchor="w", padx=10, pady=(8, 2))

        self.file_label = make_label(card_file, "No files loaded", size=9,
                                     color=TEXT_GREY)
        self.file_label.pack(anchor="w", padx=10, pady=(0, 4))

        make_button(card_file, "Load .txt File(s)", self._load_files,
                    width=28, size=9).pack(padx=10, pady=(0, 8))

        # Settings card
        card_settings = make_card(left)
        card_settings.pack(fill="x", pady=(0, 6))
        make_label(card_settings, "Settings", size=11, color=ACCENT).pack(
            anchor="w", padx=10, pady=(8, 2))

        row1 = tk.Frame(card_settings, bg=CARD_BG)
        row1.pack(fill="x", padx=10, pady=2)
        make_label(row1, "Your Reviews:", size=9).pack(side="left")
        self.entry_reviews = make_entry(row1, width=8)
        self.entry_reviews.insert(0, "0")
        self.entry_reviews.pack(side="right")

        row2 = tk.Frame(card_settings, bg=CARD_BG)
        row2.pack(fill="x", padx=10, pady=2)
        make_label(row2, "USD Rate (EGP):", size=9).pack(side="left")
        self.entry_usd_rate = make_entry(row2, width=8)
        self.entry_usd_rate.insert(0, "50.0")
        self.entry_usd_rate.pack(side="right")

        row3 = tk.Frame(card_settings, bg=CARD_BG)
        row3.pack(fill="x", padx=10, pady=(2, 8))
        make_label(row3, "Target Profit (EGP):", size=9).pack(side="left")
        self.entry_target = make_entry(row3, width=8)
        self.entry_target.insert(0, "100")
        self.entry_target.pack(side="right")

        # Game / Rank card
        card_game = make_card(left)
        card_game.pack(fill="x", pady=(0, 6))
        make_label(card_game, "Game & Rank", size=11, color=ACCENT).pack(
            anchor="w", padx=10, pady=(8, 2))

        row_game = tk.Frame(card_game, bg=CARD_BG)
        row_game.pack(fill="x", padx=10, pady=2)
        make_label(row_game, "Game:", size=9).pack(side="left")

        self.game_var = tk.StringVar()
        games = list(self.prices.keys())
        self.game_combo = ttk.Combobox(row_game, textvariable=self.game_var,
                                       values=games, state="readonly", width=18,
                                       font=(FONT_FAMILY, 9))
        self.game_combo.pack(side="right")
        if games:
            self.game_combo.current(0)
        self.game_combo.bind("<<ComboboxSelected>>", self._on_game_change)

        row_rank = tk.Frame(card_game, bg=CARD_BG)
        row_rank.pack(fill="x", padx=10, pady=(2, 8))
        make_label(row_rank, "Rank:", size=9).pack(side="left")

        self.rank_var = tk.StringVar()
        self.rank_combo = ttk.Combobox(row_rank, textvariable=self.rank_var,
                                       state="readonly", width=18,
                                       font=(FONT_FAMILY, 9))
        self.rank_combo.pack(side="right")
        self._on_game_change()

        # Calculate button
        make_button(left, "Calculate Best Price", self._calculate,
                    width=28, size=10, bg_color=GREEN,
                    fg_color="#000000").pack(pady=(4, 0))

        # ── Right panel: scrollable result area ──
        self._build_result_panel(right)

    def _build_result_panel(self, parent):
        """Build scrollable result panel."""
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        self.result_frame = tk.Frame(canvas, bg=BG)

        self.result_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.result_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        # Enable mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _on_mousewheel_linux(event):
            if event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", _on_mousewheel_linux)
        canvas.bind_all("<Button-5>", _on_mousewheel_linux)

        self.result_canvas = canvas

        # Placeholder
        make_label(self.result_frame,
                   "Load market data and click Calculate\nto see analysis results.",
                   size=11, color=TEXT_GREY, anchor="center",
                   justify="center").pack(pady=80)

    def _on_game_change(self, event=None):
        game = self.game_var.get()
        ranks = list(self.prices.get(game, {}).keys())
        self.rank_combo["values"] = ranks
        if ranks:
            self.rank_combo.current(0)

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
        names = ", ".join(os.path.basename(p) for p in paths)
        self.file_label.configure(
            text=f"{n} listings from {len(paths)} file(s)\n{names}",
            fg=GREEN
        )

    def _calculate(self):
        # Validate inputs
        try:
            my_reviews = int(self.entry_reviews.get())
            usd_rate = float(self.entry_usd_rate.get())
            target_profit = float(self.entry_target.get())
        except ValueError:
            messagebox.showerror("Input Error",
                                 "Please enter valid numbers for Reviews, "
                                 "USD Rate, and Target Profit.")
            return

        if usd_rate <= 0:
            messagebox.showerror("Input Error",
                                 "USD Rate must be greater than zero.")
            return

        game = self.game_var.get()
        rank = self.rank_var.get()
        if not game or not rank:
            messagebox.showerror("Input Error", "Please select a game and rank.")
            return

        owner_cost = self.prices.get(game, {}).get(rank, 0)

        # Filter listings
        filtered, stats = apply_smart_filter(self.loaded_listings, game, rank)

        # Compute competitor avg reviews
        if filtered:
            comp_avg_reviews = sum(l["reviews"] for l in filtered) / len(filtered)
        else:
            comp_avg_reviews = 0

        # Calculate price
        result = calculate_price(owner_cost, target_profit, usd_rate,
                                 my_reviews, comp_avg_reviews)

        # Market stats
        if filtered:
            prices_list = [l["price"] for l in filtered]
            market_min = min(prices_list)
            market_max = max(prices_list)
            market_avg = sum(prices_list) / len(prices_list)
        else:
            market_min = market_max = market_avg = 0

        # Closest competitors (top 6 by price proximity)
        sorted_comp = sorted(filtered,
                             key=lambda l: abs(l["price"] - result["suggested_usd"]))
        closest = sorted_comp[:6]

        # Render results
        self._render_results(result, stats, market_min, market_max, market_avg,
                             closest, my_reviews, comp_avg_reviews, owner_cost,
                             target_profit, usd_rate)

    def _render_results(self, result, stats, market_min, market_max, market_avg,
                        closest, my_reviews, comp_avg_reviews, owner_cost,
                        target_profit, usd_rate):
        # Clear existing
        for w in self.result_frame.winfo_children():
            w.destroy()

        rf = self.result_frame

        make_label(rf, "Analysis Result", size=14, color=ACCENT).pack(
            anchor="w", padx=8, pady=(8, 4))

        # ── Smart Filter Banner ──
        banner1 = make_card(rf)
        banner1.pack(fill="x", padx=8, pady=4)
        make_label(banner1,
                   f"Smart Filter:  {stats['total']} listings found  ->  "
                   f"{stats['noise']} noise removed  ->  "
                   f"{stats['clean']} clean",
                   size=9, color=BLUE).pack(padx=10, pady=6)

        # ── Reputation Bonus Banner ──
        bonus_pct = result["bonus"] * 100
        if bonus_pct >= 0:
            bonus_text = f"+{bonus_pct:.1f}%"
            bonus_color = GREEN
        else:
            bonus_text = f"{bonus_pct:.1f}%"
            bonus_color = RED

        banner2 = make_card(rf)
        banner2.pack(fill="x", padx=8, pady=4)
        make_label(banner2,
                   f"Reputation Bonus:  Your reviews ({my_reviews}) vs "
                   f"competitors avg ({comp_avg_reviews:.0f})  ->  "
                   f"{bonus_text} adjustment",
                   size=9, color=bonus_color).pack(padx=10, pady=6)

        # ── Target Profit Box ──
        tp_card = make_card(rf)
        tp_card.pack(fill="x", padx=8, pady=4)
        target_usd = target_profit / usd_rate
        make_label(tp_card,
                   f"Target Profit:  To earn {target_profit:.0f} EGP  ->  "
                   f"sell at ${result['required_usd']:.2f}",
                   size=9, color=TEXT_WHITE).pack(padx=10, pady=6)

        # ── Suggested Price (big) ──
        sp_card = make_card(rf)
        sp_card.pack(fill="x", padx=8, pady=6)
        sp_card.configure(highlightbackground=ACCENT)
        make_label(sp_card, "SUGGESTED PRICE", size=9,
                   color=TEXT_GREY).pack(pady=(8, 0))
        make_label(sp_card,
                   f"${result['suggested_usd']:.2f}  =  "
                   f"{result['suggested_egp']:.0f} EGP",
                   size=20, color=ACCENT).pack(pady=(0, 8))

        # ── Breakdown ──
        bd_card = make_card(rf)
        bd_card.pack(fill="x", padx=8, pady=4)
        make_label(bd_card, "Breakdown", size=11, color=ACCENT).pack(
            anchor="w", padx=10, pady=(8, 4))

        breakdown_items = [
            ("Sale Price",      f"${result['sale_price']:.2f}"),
            ("Site Fee (10%)",  f"-${result['site_fee']:.2f}"),
            ("Withdraw Fee (12%)", f"-${result['withdraw_fee']:.2f}"),
            ("Account Owner Cost", f"{owner_cost:.0f} EGP"),
            ("You Receive",     f"${result['you_receive_usd']:.2f}  =  "
                                f"{result['you_receive_egp']:.0f} EGP"),
            ("Pay Owner",       f"{result['pay_owner_egp']:.0f} EGP"),
            ("Your Profit",     f"{result['your_profit_egp']:.0f} EGP"),
        ]
        for label, value in breakdown_items:
            row = tk.Frame(bd_card, bg=CARD_BG)
            row.pack(fill="x", padx=10, pady=1)
            color = GREEN if label == "Your Profit" else TEXT_WHITE
            make_label(row, label, size=9, color=TEXT_GREY).pack(side="left")
            make_label(row, value, size=9, color=color).pack(side="right")

        tk.Frame(bd_card, bg=CARD_BG, height=6).pack()

        # ── Market Stats ──
        ms_card = make_card(rf)
        ms_card.pack(fill="x", padx=8, pady=4)
        make_label(ms_card, "Market Stats", size=11, color=ACCENT).pack(
            anchor="w", padx=10, pady=(8, 4))

        for label, value in [("Min", f"${market_min:.2f}"),
                             ("Max", f"${market_max:.2f}"),
                             ("Avg", f"${market_avg:.2f}")]:
            row = tk.Frame(ms_card, bg=CARD_BG)
            row.pack(fill="x", padx=10, pady=1)
            make_label(row, label, size=9, color=TEXT_GREY).pack(side="left")
            make_label(row, value, size=9, color=TEXT_WHITE).pack(side="right")

        tk.Frame(ms_card, bg=CARD_BG, height=6).pack()

        # ── Closest Competitors ──
        cc_card = make_card(rf)
        cc_card.pack(fill="x", padx=8, pady=4)
        make_label(cc_card, "Closest Competitors", size=11, color=ACCENT).pack(
            anchor="w", padx=10, pady=(8, 4))

        if closest:
            # Header
            hdr = tk.Frame(cc_card, bg=CARD_BG)
            hdr.pack(fill="x", padx=10, pady=(0, 2))
            for col, w in [("Name", 14), ("Price", 8), ("Reviews", 8),
                           ("Platform", 10)]:
                make_label(hdr, col, size=8, color=ACCENT, width=w).pack(
                    side="left")

            for comp in closest:
                row = tk.Frame(cc_card, bg=CARD_BG)
                row.pack(fill="x", padx=10, pady=1)
                name = comp["seller"][:14]
                make_label(row, name, size=8, color=TEXT_WHITE,
                           width=14).pack(side="left")
                make_label(row, f"${comp['price']:.2f}", size=8,
                           color=TEXT_WHITE, width=8).pack(side="left")
                make_label(row, str(comp["reviews"]), size=8,
                           color=TEXT_WHITE, width=8).pack(side="left")
                make_label(row, comp["platform"], size=8,
                           color=TEXT_WHITE, width=10).pack(side="left")
        else:
            make_label(cc_card, "No competitors found in filtered data.",
                       size=9, color=TEXT_GREY).pack(padx=10, pady=4)

        tk.Frame(cc_card, bg=CARD_BG, height=6).pack()

        # ── Tip ──
        tip_card = make_card(rf)
        tip_card.pack(fill="x", padx=8, pady=(4, 8))
        make_label(tip_card,
                   "Tip: Price slightly below the suggested price to sell "
                   "faster, or above to maximize profit.",
                   size=8, color=TEXT_GREY, wraplength=500,
                   justify="left").pack(padx=10, pady=8)

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB 2: Boosting
    # ══════════════════════════════════════════════════════════════════════════

    def _build_boosting_tab(self):
        tab = tk.Frame(self.container, bg=BG)
        self.tabs["Boosting"] = tab

        # Input card
        inp_card = make_card(tab)
        inp_card.pack(fill="x", padx=8, pady=(0, 8))
        make_label(inp_card, "Boosting Profit Calculator", size=13,
                   color=ACCENT).pack(anchor="w", padx=10, pady=(8, 4))

        row1 = tk.Frame(inp_card, bg=CARD_BG)
        row1.pack(fill="x", padx=10, pady=2)
        make_label(row1, "Target Profit (EGP):", size=9).pack(side="left")
        self.boost_target = make_entry(row1, width=10)
        self.boost_target.insert(0, "100")
        self.boost_target.pack(side="right")

        row2 = tk.Frame(inp_card, bg=CARD_BG)
        row2.pack(fill="x", padx=10, pady=2)
        make_label(row2, "USD Rate (EGP):", size=9).pack(side="left")
        self.boost_rate = make_entry(row2, width=10)
        self.boost_rate.insert(0, "50.0")
        self.boost_rate.pack(side="right")

        make_button(inp_card, "Calculate", self._calc_boosting,
                    width=24, size=10, bg_color=GREEN,
                    fg_color="#000000").pack(padx=10, pady=(6, 10))

        # Result table
        self.boost_result_frame = tk.Frame(tab, bg=BG)
        self.boost_result_frame.pack(fill="both", expand=True, padx=8)

    def _calc_boosting(self):
        try:
            target = float(self.boost_target.get())
            rate = float(self.boost_rate.get())
        except ValueError:
            messagebox.showerror("Input Error",
                                 "Enter valid numbers for Target Profit and USD Rate.")
            return

        if rate <= 0:
            messagebox.showerror("Input Error",
                                 "USD Rate must be greater than zero.")
            return

        # Clear
        for w in self.boost_result_frame.winfo_children():
            w.destroy()

        card = make_card(self.boost_result_frame)
        card.pack(fill="both", expand=True, pady=4)

        make_label(card, "Boosting Profit Comparison", size=12,
                   color=ACCENT).pack(anchor="w", padx=10, pady=(8, 6))

        # Header
        hdr = tk.Frame(card, bg=CARD_BG)
        hdr.pack(fill="x", padx=10, pady=(0, 4))
        for col, w in [("Charge (EGP)", 14), ("Charge (USD)", 12),
                       ("After Fees (EGP)", 16), ("Profit (EGP)", 12)]:
            make_label(hdr, col, size=9, color=ACCENT, width=w).pack(side="left")

        # Separator
        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=10)

        amounts = [100, 150, 200, 250, 300, 400, 500]
        for egp in amounts:
            usd = egp / rate
            # After site fee (10%) and withdraw fee (12%)
            after_fees_usd = usd * 0.90 * 0.88
            after_fees_egp = after_fees_usd * rate
            profit = after_fees_egp

            row = tk.Frame(card, bg=CARD_BG)
            row.pack(fill="x", padx=10, pady=1)

            profit_color = GREEN if profit >= target else TEXT_WHITE

            make_label(row, f"{egp} EGP", size=9, color=TEXT_WHITE,
                       width=14).pack(side="left")
            make_label(row, f"${usd:.2f}", size=9, color=TEXT_WHITE,
                       width=12).pack(side="left")
            make_label(row, f"{after_fees_egp:.0f} EGP", size=9,
                       color=TEXT_WHITE, width=16).pack(side="left")
            make_label(row, f"{profit:.0f} EGP", size=9,
                       color=profit_color, width=12).pack(side="left")

        tk.Frame(card, bg=CARD_BG, height=8).pack()

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB 3: Prices
    # ══════════════════════════════════════════════════════════════════════════

    def _build_prices_tab(self):
        tab = tk.Frame(self.container, bg=BG)
        self.tabs["Prices"] = tab

        make_label(tab, "Owner Costs (EGP) - Edit & Save", size=13,
                   color=ACCENT).pack(anchor="w", padx=10, pady=(8, 4))

        # Scrollable area
        canvas = tk.Canvas(tab, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=BG)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.price_entries = {}

        for game, ranks in self.prices.items():
            card = make_card(scroll_frame)
            card.pack(fill="x", padx=8, pady=4)

            make_label(card, game, size=11, color=ACCENT).pack(
                anchor="w", padx=10, pady=(8, 4))

            for rank_name, cost in ranks.items():
                row = tk.Frame(card, bg=CARD_BG)
                row.pack(fill="x", padx=10, pady=1)
                make_label(row, rank_name, size=9, color=TEXT_WHITE).pack(
                    side="left")
                e = make_entry(row, width=8)
                e.insert(0, str(cost))
                e.pack(side="right")
                self.price_entries[(game, rank_name)] = e

            tk.Frame(card, bg=CARD_BG, height=4).pack()

        # Save button
        make_button(tab, "Save Prices", self._save_prices,
                    width=20, size=11, bg_color=ACCENT,
                    fg_color="#000000").pack(pady=10)

    def _save_prices(self):
        for (game, rank), entry in self.price_entries.items():
            try:
                val = float(entry.get())
            except ValueError:
                messagebox.showerror("Error",
                                     f"Invalid value for {game} - {rank}")
                return
            self.prices[game][rank] = val

        save_prices(self.prices)

        # Also update the Sell tab combos in case games/ranks changed
        self._on_game_change()

        messagebox.showinfo("Saved", "Prices saved successfully!")


# ─── Entry point ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Style the ttk comboboxes to match dark theme
    app = KPricerApp()

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TCombobox",
                     fieldbackground=INPUT_BG,
                     background=INPUT_BG,
                     foreground=TEXT_WHITE,
                     arrowcolor=ACCENT,
                     bordercolor=BORDER,
                     lightcolor=BORDER,
                     darkcolor=BORDER)
    style.map("TCombobox",
              fieldbackground=[("readonly", INPUT_BG)],
              foreground=[("readonly", TEXT_WHITE)])

    app.mainloop()
