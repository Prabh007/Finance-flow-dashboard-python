import json                                   # for loading/saving data
import os                                     # for file operations
import uuid                                   # for generating unique IDs
from datetime import datetime, date           # for date handling
import tkinter as tk                          # for GUI
from tkinter import ttk, messagebox           # for GUI components

# ----------------- DPI FIX (sharp on Windows) -----------------
try:
    import ctypes                               # for DPI fix
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor DPI
except Exception:
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception: # for older Windows versions
        pass
# -------------------------------------------------------------


APP_TITLE = "FinanceFlow" # application title
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(BASE_DIR, "finance_data.json") # JSON file for data storage
TXT_FILE = os.path.join(BASE_DIR, "finance_data.txt") # TXT file for data export

CATEGORIES = ["Rent", "Food", "Utilities", "Transport", "Entertainment", "Bills", "Health", "Shopping", "Other"] # categories

# --- Colors ---
SIDEBAR_BG = "#1A1F2C" # sidebar background color
ACTIVE_BAR = "#3B82F6" # active bar color
MAIN_BG = "#F8FAFC" # main background color
CARD_BG = "#FFFFFF" # card background color
CARD_BORDER = "#E2E8F0" # card border color
MUTED = "#64748B" # muted color
TEXT = "#0F172A" # text color
HEADER_BG = "#F1F5F9" # header background color

DONUT_COLORS = ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#14B8A6", "#F97316"] # donut colors


def money(n: float) -> str: # formats a number as currency
    return f"${n:,.2f}"


def parse_amount(raw: str) -> float: # parses a string as a float
    raw = raw.strip()
    if not raw:
        raise ValueError("Amount is required.")
    raw = raw.replace(",", "").replace("$", "")
    val = float(raw)
    if val <= 0:
        raise ValueError("Amount must be greater than 0.")
    return val


def parse_date(raw: str) -> str:
    raw = raw.strip()
    if raw == "":
        return date.today().strftime("%Y-%m-%d")
    try:
        return datetime.strptime(raw, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("Date must be YYYY-MM-DD (example: 2025-12-01).")


def round_rect_points(x1, y1, x2, y2, r): # returns the points for a rounded rectangle
    return [
        x1 + r, y1,                # top left
        x2 - r, y1,                # top right
        x2, y1,                    # top right
        x2, y1 + r,                # top right
        x2, y2 - r,                # bottom right
        x2, y2,                    # bottom right
        x2 - r, y2,                # bottom right
        x1 + r, y2,                # bottom right
        x1, y2,                    # bottom right
        x1, y2 - r,                # bottom right
        x1, y1 + r,                # bottom right
        x1, y1                     # bottom right
    ]


class DataManager:
    """Handles loading/saving JSON and exporting TXT."""
    def __init__(self, json_path=JSON_FILE, txt_path=TXT_FILE):
        self.json_path = json_path
        self.txt_path = txt_path

    def load(self):
        if not os.path.exists(self.json_path):
            return {"entries": []}
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict) or "entries" not in data or not isinstance(data["entries"], list):
                raise ValueError("Invalid JSON structure.")
            return data
        except Exception as e:
            raise RuntimeError(f"Could not load data: {e}")

    def save(self, data): # saves the data to JSON
        with open(self.json_path, "w", encoding="utf-8") as f: # opens the JSON file
            json.dump(data, f, indent=2) # saves the data to JSON
        self.export_txt(data)

    def export_txt(self, data): # exports the data to TXT
        lines = [
            "FinanceFlow Export",
            f"Saved: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "-" * 72
        ]
        for e in sorted(data["entries"], key=lambda x: x.get("date", ""), reverse=True): # sorts the entries by date
            if e["type"] == "income":
                lines.append(f"[INCOME]  {e['date']}  {e['source']:<20} {money(e['amount']):>12}  (id={e['id']})") # appends the income to the lines
            else:
                lines.append(f"[EXPENSE] {e['date']}  {e['description']:<20} {e['category']:<12} {money(e['amount']):>12}  (id={e['id']})") # appends the expense to the lines
        lines.append("-" * 72)

        ti = sum(e["amount"] for e in data["entries"] if e["type"] == "income") # total income
        te = sum(e["amount"] for e in data["entries"] if e["type"] == "expense") # total expenses
        bal = ti - te # remaining balance
        lines += [
            f"Total Income:        {money(ti)}", # appends the total income to the lines
            f"Total Expenses:      {money(te)}", # appends the total expenses to the lines
            f"Remaining Balance:   {money(bal)}" # appends the remaining balance to the lines
        ]
        with open(self.txt_path, "w", encoding="utf-8") as f: # writes the lines to the TXT file
            f.write("\n".join(lines))


class RoundedCard(tk.Frame): # creates a rounded card
    def __init__(self, parent, width, height, radius=12, bg=CARD_BG, border=CARD_BORDER, shadow=True):
        super().__init__(parent, bg=MAIN_BG, highlightthickness=0)

        self.canvas = tk.Canvas(self, width=width, height=height, bg=MAIN_BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=False)

        if shadow:
            sx, sy = 2, 4
            self._draw_round(6 + sx, 6 + sy, width - 6 + sx, height - 6 + sy, radius,
                             fill="#0B1220", outline="#0B1220")

        self._draw_round(6, 6, width - 6, height - 6, radius, fill=border, outline=border)
        self._draw_round(7, 7, width - 7, height - 7, radius, fill=bg, outline=bg)

        self.body = tk.Frame(self.canvas, bg=bg, highlightthickness=0)
        self.canvas.create_window((12, 12), window=self.body, anchor="nw", width=width - 24, height=height - 24)

    def _draw_round(self, x1, y1, x2, y2, r, fill, outline):
        pts = round_rect_points(x1, y1, x2, y2, r)
        self.canvas.create_polygon(pts, smooth=True, splinesteps=24, fill=fill, outline=outline)


class LeftAlignedTreeview(tk.Frame): # creates a left-aligned treeview
    """
    A Treeview with fixed-width columns that stay close together on the left.
    No stretching - columns maintain their exact widths.
    Scrollbars only appear when needed.
    """
    
    def __init__(self, parent, columns, headings, widths, anchors, style="Treeview", **kwargs):
        super().__init__(parent, bg=CARD_BG)
        
        self.columns = columns
        self.headings = headings
        self.widths = widths
        self.anchors = anchors
        
        # Create treeview
        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            style=style,
            **kwargs
        )
        
        # Configure columns with FIXED widths, NO stretch
        for col, heading, width, anchor in zip(columns, headings, widths, anchors):
            self.tree.heading(col, text=heading, anchor="w" if anchor == "w" else "e")
            # Key: stretch=False keeps columns at fixed width
            self.tree.column(col, width=width, minwidth=width, anchor=anchor, stretch=False)
        
        # Scrollbars - only vertical, horizontal hidden by default
        self.yscroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self._on_yscroll)
        
        # Layout using grid - scrollbar hidden initially
        self.tree.grid(row=0, column=0, sticky="nsew")
        # Don't grid yscroll initially - will show when needed
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Track if scrollbar is visible
        self._yscroll_visible = False
    
    def _on_yscroll(self, first, last):
        """Show/hide scrollbar based on content."""
        # If all content visible (first=0, last=1), hide scrollbar
        if float(first) <= 0.0 and float(last) >= 1.0:
            if self._yscroll_visible:
                self.yscroll.grid_remove()
                self._yscroll_visible = False
        else:
            if not self._yscroll_visible:
                self.yscroll.grid(row=0, column=1, sticky="ns")
                self._yscroll_visible = True
        self.yscroll.set(first, last)
    
    def insert(self, *args, **kwargs):
        return self.tree.insert(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        return self.tree.delete(*args, **kwargs)
    
    def get_children(self, *args, **kwargs):
        return self.tree.get_children(*args, **kwargs)
    
    def selection(self, *args, **kwargs):
        return self.tree.selection(*args, **kwargs)
    
    def item(self, *args, **kwargs):
        return self.tree.item(*args, **kwargs)
    
    def tag_configure(self, *args, **kwargs):
        return self.tree.tag_configure(*args, **kwargs)


class FinanceFlowApp(tk.Tk): # main application window
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE) # sets the title of the window

        self.geometry("1320x780") # sets the size of the window
        self.minsize(800, 600) # sets the minimum size of the window

        self.configure(bg="#EAF0F8") # sets the background color of the window

        self.FONT_H1 = ("Segoe UI", 20, "bold") # sets the font for the main title
        self.FONT_SUB = ("Segoe UI", 11) # sets the font for the subtitle
        self.FONT_MUTED = ("Segoe UI", 10) # sets the font for the muted text
        self.FONT_KPI = ("Segoe UI Semibold", 18) # sets the font for the KPI
        self.FONT_CARD_TITLE = ("Segoe UI", 10, "bold") # sets the font for the card title

        self.store = DataManager(JSON_FILE, TXT_FILE)
        self.data = {"entries": []}
        self.nav_var = tk.StringVar(value="dashboard")

        self._build_style() # builds the style
        self._build_shell() # builds the shell
        self._safe_load() # loads the data
        self.refresh_all() # refreshes the UI

    def _safe_load(self):
        try:
            self.data = self.store.load()
        except Exception as e:
            messagebox.showwarning("Load Error", f"{e}\n\nStarting with empty data.")
            self.data = {"entries": []}

    def _save(self):
        self.store.save(self.data)

    def _build_style(self): # builds the style
        style = ttk.Style(self)
        style.theme_use("clam")

        # default tables
        style.configure("Treeview",
                        font=("Segoe UI", 10),
                        rowheight=34,
                        background="#FFFFFF",
                        fieldbackground="#FFFFFF",
                        foreground=TEXT,
                        borderwidth=1,
                        relief="solid")
        style.configure("Treeview.Heading",
                        font=("Segoe UI", 10, "bold"),
                        background=HEADER_BG,
                        foreground=MUTED,
                        relief="flat")
        style.map("Treeview",
                  background=[("selected", "#DCE6FF")],
                  foreground=[("selected", "#0F172A")])

        # compact recent activity table
        style.configure("Recent.Treeview",
                        font=("Segoe UI", 9),
                        rowheight=26,
                        background="#FFFFFF",
                        fieldbackground="#FFFFFF",
                        foreground=TEXT)
        style.configure("Recent.Treeview.Heading",
                        font=("Segoe UI", 9, "bold"),
                        background=HEADER_BG,
                        foreground=MUTED)

    def _build_shell(self): # builds the shell
        outer = tk.Frame(self, bg="#EAF0F8")
        outer.pack(fill="both", expand=True, padx=18, pady=18)

        self.app_surface = tk.Frame(outer, bg=MAIN_BG)
        self.app_surface.pack(fill="both", expand=True)

        self.app_surface.grid_rowconfigure(0, weight=1)
        self.app_surface.grid_columnconfigure(1, weight=1)

        self.sidebar = tk.Frame(self.app_surface, bg=SIDEBAR_BG, width=260)
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.grid_propagate(False)

        self.main = tk.Frame(self.app_surface, bg=MAIN_BG)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._build_sidebar()
        self._build_pages()

    def _build_sidebar(self): # builds the sidebar
        top = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        top.pack(fill="x", padx=18, pady=(18, 12))

        tk.Label(top, text="🍃", bg=SIDEBAR_BG, fg="white", font=("Segoe UI", 16)).pack(side="left")
        tk.Label(top, text="FinanceFlow", bg=SIDEBAR_BG, fg="white",
                 font=("Segoe UI", 12, "bold")).pack(side="left", padx=8)

        self.nav = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        self.nav.pack(fill="x", padx=10, pady=(8, 8))

        self.nav_items = {}
        for name, text in [("dashboard", "Dashboard"), ("income", "Income"), ("expenses", "Expenses")]:
            self.nav_items[name] = self._nav_radio_item(name, text)

        tk.Frame(self.sidebar, bg=SIDEBAR_BG).pack(fill="both", expand=True)

        bal_box = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        bal_box.pack(fill="x", padx=18, pady=(0, 12))

        tk.Label(bal_box, text="Remaining Balance", bg=SIDEBAR_BG, fg="#CBD5E1",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")

        self.sidebar_balance = tk.Label(bal_box, text="$0.00", bg=SIDEBAR_BG, fg="white",
                                        font=("Segoe UI Semibold", 18))
        self.sidebar_balance.pack(anchor="w", pady=(6, 0))

        tk.Label(self.sidebar, text="Developed by Prabhat Tripathi",
                 bg=SIDEBAR_BG, fg="#94A3B8", font=("Segoe UI", 10, "bold")).pack(pady=(0, 16))

        self._set_active_nav(self.nav_var.get())

    def _nav_radio_item(self, value, text): # creates a navigation radio item
        row = tk.Frame(self.nav, bg=SIDEBAR_BG)
        row.pack(fill="x", pady=4)

        accent = tk.Frame(row, bg=SIDEBAR_BG, width=4, height=34)
        accent.pack(side="left")

        rb = tk.Radiobutton(
            row,
            text=text,
            variable=self.nav_var,
            value=value,
            command=lambda v=value: self.show_page(v),
            bg=SIDEBAR_BG,
            fg="#E2E8F0",
            activebackground=SIDEBAR_BG,
            activeforeground="white",
            selectcolor=SIDEBAR_BG,
            font=("Segoe UI", 11),
            bd=0,
            anchor="w",
            padx=10
        )
        rb.pack(side="left", fill="x", expand=True, ipady=6)

        return {"accent": accent, "rb": rb}

    def _set_active_nav(self, name): # sets the active navigation item
        for key, item in self.nav_items.items():
            if key == name:
                item["accent"].configure(bg=ACTIVE_BAR)
                item["rb"].configure(fg="white")
            else:
                item["accent"].configure(bg=SIDEBAR_BG)
                item["rb"].configure(fg="#E2E8F0")

    def _build_pages(self): # builds the pages
        self.pages = {
            "dashboard": tk.Frame(self.main, bg=MAIN_BG),
            "income": tk.Frame(self.main, bg=MAIN_BG),
            "expenses": tk.Frame(self.main, bg=MAIN_BG)
        }
        for p in self.pages.values():
            p.grid(row=0, column=0, sticky="nsew")

        self._build_dashboard(self.pages["dashboard"])
        self._build_income(self.pages["income"])
        self._build_expenses(self.pages["expenses"])
        self.show_page("dashboard")

    def show_page(self, name): # shows the page
        self.pages[name].tkraise()
        self.nav_var.set(name)
        self._set_active_nav(name)

    # ---------------- DASHBOARD ----------------
    def _build_dashboard(self, root): # builds the dashboard
        header = tk.Frame(root, bg=MAIN_BG)
        header.pack(fill="x", padx=24, pady=(18, 10))
        tk.Label(header, text="Financial Overview", bg=MAIN_BG, fg=TEXT, font=self.FONT_H1).pack(anchor="w")
        tk.Label(header, text="Track your financial health at a glance.",
                 bg=MAIN_BG, fg=MUTED, font=self.FONT_SUB).pack(anchor="w", pady=(4, 0))

        kpi_row = tk.Frame(root, bg=MAIN_BG)
        kpi_row.pack(fill="x", padx=24, pady=(10, 0))

        self.kpi_income = self._kpi_card(kpi_row, "Total Income")
        self.kpi_income.pack(side="left", padx=(0, 20))

        self.kpi_exp = self._kpi_card(kpi_row, "Total Expenses")
        self.kpi_exp.pack(side="left", padx=(0, 20))

        self.kpi_bal = self._kpi_card(kpi_row, "Savings / Balance")
        self.kpi_bal.pack(side="left")

        row2 = tk.Frame(root, bg=MAIN_BG)
        row2.pack(fill="both", expand=True, padx=24, pady=(24, 18))

        self.card_donut = RoundedCard(row2, width=470, height=320, radius=12, shadow=True)
        self.card_donut.pack(side="left", padx=(0, 24), fill="y")
        self._build_donut_card(self.card_donut.body)

        self.card_recent = RoundedCard(row2, width=820, height=280, radius=12, shadow=True)
        self.card_recent.pack(side="left", fill="both", expand=True)
        self._build_recent_table(self.card_recent.body)

    def _kpi_card(self, parent, title): # builds a KPI card
        card = RoundedCard(parent, width=280, height=110, radius=12, shadow=True)
        body = card.body
        body.grid_columnconfigure(0, weight=1)

        tk.Label(body, text=title, bg=CARD_BG, fg=MUTED, font=self.FONT_CARD_TITLE).grid(row=0, column=0, sticky="w")
        val = tk.Label(body, text="$0.00", bg=CARD_BG, fg=TEXT, font=self.FONT_KPI, anchor="e")
        val.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        card.value_label = val
        return card

    def _build_donut_card(self, root): # builds a donut card
        tk.Label(root, text="Expenses by Category", bg=CARD_BG, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")

        mid = tk.Frame(root, bg=CARD_BG)
        mid.pack(fill="both", expand=True, pady=(10, 0))

        self.donut_canvas = tk.Canvas(mid, width=240, height=240, bg=CARD_BG, highlightthickness=0)
        self.donut_canvas.pack(side="left", padx=(0, 12))

        self.legend = tk.Frame(mid, bg=CARD_BG)
        self.legend.pack(side="left", fill="both", expand=True)

        self.donut_note = tk.Label(root, text="", bg=CARD_BG, fg=MUTED, font=self.FONT_MUTED)
        self.donut_note.pack(anchor="w", pady=(6, 0))

    # ---------------- RECENT ACTIVITY ----------------
    def _build_recent_table(self, root): # builds a recent activity table
        tk.Label(root, text="Recent Activity", bg=CARD_BG, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")

        self.recent_wrap = tk.Frame(root, bg=CARD_BG)
        self.recent_wrap.pack(fill="both", expand=True, pady=(10, 0))

        # Fixed widths: TYPE=70, SOURCE=100, AMOUNT=90, DATE=90 = 350 total
        # Columns stay close together on the left
        self.recent_tree = LeftAlignedTreeview(
            self.recent_wrap,
            columns=("type", "source", "amount", "date"),
            headings=("TYPE", "SOURCE", "AMOUNT", "DATE"),
            widths=(70, 100, 90, 90),
            anchors=("w", "w", "e", "w"),
            style="Recent.Treeview"
        )
        self.recent_tree.pack(fill="both", expand=True)
        
        self.recent_tree.tag_configure("odd", background="#FFFFFF")
        self.recent_tree.tag_configure("even", background="#F8FAFC")

    # ---------------- INCOME PAGE ----------------
    def _build_income(self, root): # builds the income page
        tk.Label(root, text="Income", bg=MAIN_BG, fg=TEXT, font=self.FONT_H1).pack(anchor="w", padx=24, pady=(18, 10))
        tk.Label(root, text="Add and manage your income sources.", bg=MAIN_BG, fg=MUTED,
                 font=self.FONT_SUB).pack(anchor="w", padx=24)

        wrap = tk.Frame(root, bg=MAIN_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=18)

        left = RoundedCard(wrap, width=350, height=430, radius=12, shadow=True)
        left.pack(side="left", padx=(0, 24), fill="y")
        form = left.body

        tk.Label(form, text="Add Income", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")

        tk.Label(form, text="Source", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(14, 4))
        self.in_source = ttk.Entry(form)
        self.in_source.pack(fill="x")

        tk.Label(form, text="Amount", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 4))
        self.in_amount = ttk.Entry(form)
        self.in_amount.pack(fill="x")

        tk.Label(form, text="Date (YYYY-MM-DD)", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 4))
        self.in_date = ttk.Entry(form)
        self.in_date.insert(0, date.today().strftime("%Y-%m-%d"))
        self.in_date.pack(fill="x")

        btns = tk.Frame(form, bg=CARD_BG)
        btns.pack(fill="x", pady=(16, 0))

        tk.Button(btns, text="Add Income", command=self.add_income,
                  bg="#3B82F6", fg="white", bd=0, font=("Segoe UI Semibold", 11),
                  activebackground="#2563EB", padx=14, pady=10).pack(side="left", fill="x", expand=True, padx=(0, 10))

        tk.Button(btns, text="Delete Selected", command=self.delete_selected_income,
                  bg="#EF4444", fg="white", bd=0, font=("Segoe UI Semibold", 11),
                  activebackground="#DC2626", padx=14, pady=10).pack(side="left", fill="x", expand=True)

        right = RoundedCard(wrap, width=760, height=430, radius=12, shadow=True)
        right.pack(side="left", fill="both", expand=True)
        box = right.body

        tk.Label(box, text="Income List", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")

        self.income_wrap = tk.Frame(box, bg=CARD_BG)
        self.income_wrap.pack(fill="both", expand=True, pady=(10, 0))

        # Fixed widths: SOURCE=150, AMOUNT=100, DATE=100 = 350 total
        self.tree_income = LeftAlignedTreeview(
            self.income_wrap,
            columns=("source", "amount", "date"),
            headings=("Source", "Amount", "Date"),
            widths=(150, 100, 100),
            anchors=("w", "e", "w")
        )
        self.tree_income.pack(fill="both", expand=True)

    # ---------------- EXPENSES PAGE ----------------
    def _build_expenses(self, root):
        tk.Label(root, text="Expenses", bg=MAIN_BG, fg=TEXT, font=self.FONT_H1).pack(anchor="w", padx=24, pady=(18, 10))
        tk.Label(root, text="Track your spending and manage categories.", bg=MAIN_BG, fg=MUTED,
                 font=self.FONT_SUB).pack(anchor="w", padx=24)

        wrap = tk.Frame(root, bg=MAIN_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=18)

        left = RoundedCard(wrap, width=350, height=430, radius=12, shadow=True)
        left.pack(side="left", padx=(0, 24), fill="y")
        form = left.body

        tk.Label(form, text="Add Expense", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")

        tk.Label(form, text="Description", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(14, 4))
        self.ex_desc = ttk.Entry(form)
        self.ex_desc.pack(fill="x")

        tk.Label(form, text="Category", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 4))
        self.ex_cat = ttk.Combobox(form, values=CATEGORIES, state="readonly")
        self.ex_cat.set("Rent")
        self.ex_cat.pack(fill="x")

        tk.Label(form, text="Amount", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 4))
        self.ex_amount = ttk.Entry(form)
        self.ex_amount.pack(fill="x")

        tk.Label(form, text="Date (YYYY-MM-DD)", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 4))
        self.ex_date = ttk.Entry(form)
        self.ex_date.insert(0, date.today().strftime("%Y-%m-%d"))
        self.ex_date.pack(fill="x")

        btns = tk.Frame(form, bg=CARD_BG)
        btns.pack(fill="x", pady=(16, 0))

        tk.Button(btns, text="Add Expense", command=self.add_expense,
                  bg="#3B82F6", fg="white", bd=0, font=("Segoe UI Semibold", 11),
                  activebackground="#2563EB", padx=14, pady=10).pack(side="left", fill="x", expand=True, padx=(0, 10))

        tk.Button(btns, text="Delete Selected", command=self.delete_selected_expense,
                  bg="#EF4444", fg="white", bd=0, font=("Segoe UI Semibold", 11),
                  activebackground="#DC2626", padx=14, pady=10).pack(side="left", fill="x", expand=True)

        right = RoundedCard(wrap, width=760, height=430, radius=12, shadow=True)
        right.pack(side="left", fill="both", expand=True)
        box = right.body

        tk.Label(box, text="Expenses List", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")

        self.exp_wrap = tk.Frame(box, bg=CARD_BG)
        self.exp_wrap.pack(fill="both", expand=True, pady=(10, 0))

        # Fixed widths: DESC=120, CAT=90, AMOUNT=85, DATE=105 = 400 total
        self.tree_exp = LeftAlignedTreeview(
            self.exp_wrap,
            columns=("desc", "cat", "amount", "date"),
            headings=("Description", "Category", "Amount", "Date"),
            widths=(120, 90, 85, 105),
            anchors=("w", "w", "e", "w")
        )
        self.tree_exp.pack(fill="both", expand=True)

    # ---------------- Totals / Refresh ----------------
    def _totals(self):
        ti = sum(e["amount"] for e in self.data["entries"] if e["type"] == "income")
        te = sum(e["amount"] for e in self.data["entries"] if e["type"] == "expense")
        return ti, te, ti - te

    def refresh_all(self):
        self._refresh_tables()
        self._refresh_dashboard()

    def _refresh_dashboard(self):
        ti, te, bal = self._totals()
        self.kpi_income.value_label.configure(text=money(ti))
        self.kpi_exp.value_label.configure(text=money(te))
        self.kpi_bal.value_label.configure(text=money(bal))
        self.sidebar_balance.configure(text=money(bal))

        self._draw_donut()
        self._refresh_recent_tree()

    def _refresh_tables(self):
        for i in self.tree_income.get_children():
            self.tree_income.delete(i)
        incomes = sorted([e for e in self.data["entries"] if e["type"] == "income"],
                         key=lambda x: x["date"], reverse=True)
        for e in incomes:
            self.tree_income.insert("", "end", values=(e["source"], money(e["amount"]), e["date"]), tags=(e["id"],))

        for i in self.tree_exp.get_children():
            self.tree_exp.delete(i)
        expenses = sorted([e for e in self.data["entries"] if e["type"] == "expense"],
                          key=lambda x: x["date"], reverse=True)
        for e in expenses:
            self.tree_exp.insert("", "end",
                                 values=(e["description"], e["category"], money(e["amount"]), e["date"]),
                                 tags=(e["id"],))

    def _refresh_recent_tree(self):
        for item in self.recent_tree.get_children():
            self.recent_tree.delete(item)

        entries = sorted(self.data["entries"], key=lambda x: x.get("date", ""), reverse=True)[:12]
        for idx, e in enumerate(entries):
            t = "Income" if e["type"] == "income" else "Expense"
            src = e.get("source", "") if e["type"] == "income" else e.get("description", "")
            tag = "even" if idx % 2 == 0 else "odd"
            self.recent_tree.insert("", "end", values=(t, src, money(e["amount"]), e["date"]), tags=(tag,))

    # ---------------- Donut ----------------
    def _draw_donut(self):
        self.donut_canvas.delete("all")
        for w in self.legend.winfo_children():
            w.destroy()

        expenses = [e for e in self.data["entries"] if e["type"] == "expense"]
        if not expenses:
            self.donut_note.configure(text="No expenses yet")
            self.donut_canvas.create_text(120, 120, text="No expenses yet", fill=MUTED,
                                          font=("Segoe UI", 11, "bold"))
            return

        sums = {}
        for e in expenses:
            sums[e["category"]] = sums.get(e["category"], 0.0) + e["amount"]

        items = sorted(sums.items(), key=lambda x: x[1], reverse=True)[:5]
        total = sum(v for _, v in items) or 1.0

        cx, cy = 120, 120
        r_outer = 92
        r_inner = 58

        start = 90
        for idx, (cat, val) in enumerate(items):
            extent = (val / total) * 360
            color = DONUT_COLORS[idx % len(DONUT_COLORS)]
            self.donut_canvas.create_arc(cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer,
                                         start=start, extent=-extent, fill=color, outline=color)
            start -= extent

        self.donut_canvas.create_oval(cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner,
                                      fill=CARD_BG, outline=CARD_BG)

        for idx, (cat, val) in enumerate(items):
            pct = round((val / total) * 100)
            row = tk.Frame(self.legend, bg=CARD_BG)
            row.pack(fill="x", pady=6)

            dot = tk.Canvas(row, width=12, height=12, bg=CARD_BG, highlightthickness=0)
            dot.pack(side="left")
            dot.create_oval(2, 2, 10, 10, fill=DONUT_COLORS[idx % len(DONUT_COLORS)], outline="")

            tk.Label(row, text=f"  {cat}", bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10)).pack(side="left")
            tk.Label(row, text=f"{pct}%", bg=CARD_BG, fg=MUTED, font=("Segoe UI", 10)).pack(side="right")

        self.donut_note.configure(text="")

    # ---------------- Actions ----------------
    def add_income(self): # adds income
        try:
            source = self.in_source.get().strip() # gets the income source
            if not source:
                raise ValueError("Income source is required.")
            amount = parse_amount(self.in_amount.get()) # gets the income amount
            d = parse_date(self.in_date.get()) # gets the income date

            self.data["entries"].append({
                "id": uuid.uuid4().hex,
                "type": "income", # sets the income type
                "source": source,
                "amount": float(amount),
                "date": d
            })
            self._save()
            self.refresh_all()
            self.in_source.delete(0, tk.END)
            self.in_amount.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Invalid Income Entry", str(e)) # shows an error message if the income entry is invalid

    def add_expense(self):
        try:
            desc = self.ex_desc.get().strip() # gets the expense description
            if not desc:
                raise ValueError("Expense description is required.")
            cat = self.ex_cat.get().strip() or "Other" # gets the expense category
            amount = parse_amount(self.ex_amount.get()) # gets the expense amount
            d = parse_date(self.ex_date.get()) # gets the expense date

            self.data["entries"].append({
                "id": uuid.uuid4().hex,
                "type": "expense", # sets the expense type
                "description": desc,
                "category": cat,
                "amount": float(amount),
                "date": d
            })
            self._save()
            self.refresh_all()
            self.ex_desc.delete(0, tk.END)
            self.ex_amount.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Invalid Expense Entry", str(e)) # shows an error message if the expense entry is invalid

    def delete_selected_income(self): # deletes the selected income
        sel = self.tree_income.selection()
        if not sel:
            messagebox.showinfo("Delete Income", "Select an income row to delete.") # shows an error message if no income is selected
            return
        entry_id = self.tree_income.item(sel[0], "tags")[0]
        if not messagebox.askyesno("Confirm Delete", "Delete selected income entry?"): # asks for confirmation
            return
        self.data["entries"] = [e for e in self.data["entries"] if e["id"] != entry_id] # deletes the selected income
        self._save()
        self.refresh_all() # refreshes the UI

    def delete_selected_expense(self):
        sel = self.tree_exp.selection()
        if not sel:
            messagebox.showinfo("Delete Expense", "Select an expense row to delete.")
            return
        entry_id = self.tree_exp.item(sel[0], "tags")[0]
        if not messagebox.askyesno("Confirm Delete", "Delete selected expense entry?"):
            return
        self.data["entries"] = [e for e in self.data["entries"] if e["id"] != entry_id]
        self._save()
        self.refresh_all()


if __name__ == "__main__":
    app = FinanceFlowApp()
    app.mainloop()