import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "data" / "inventory.json"

SAMPLE_DATA = {
    "Aisle A": {
        "Bin 01": {
            "ITM-1001": {"name": "Wireless Mouse", "quantity": 24, "threshold": 10},
            "ITM-1002": {"name": "USB-C Cable", "quantity": 7, "threshold": 12},
        },
        "Bin 02": {
            "ITM-1003": {"name": "Mechanical Keyboard", "quantity": 15, "threshold": 5},
        },
    },
    "Aisle B": {
        "Bin 01": {
            "ITM-1004": {"name": "HDMI Cable", "quantity": 4, "threshold": 8},
            "ITM-1005": {"name": "Laptop Stand", "quantity": 18, "threshold": 6},
        },
    },
}


class ScrollableFrame(tk.Frame):
    """A vertical scrollable frame that resizes its inner content to the canvas."""

    def __init__(self, parent, bg="#0f172a", **kwargs):
        super().__init__(parent, bg=bg, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)

        self.window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.inner.bind("<Configure>", self._update_scrollregion)
        self.canvas.bind("<Configure>", self._resize_inner)
        self.canvas.bind_all("<MouseWheel>", self._mousewheel)
        self.canvas.bind_all("<Button-4>", self._linux_scroll_up)
        self.canvas.bind_all("<Button-5>", self._linux_scroll_down)

    def _update_scrollregion(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _resize_inner(self, event):
        self.canvas.itemconfigure(self.window_id, width=event.width)

    def _mousewheel(self, event):
        if self.winfo_exists() and self.winfo_ismapped():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _linux_scroll_up(self, _event):
        if self.winfo_exists() and self.winfo_ismapped():
            self.canvas.yview_scroll(-1, "units")

    def _linux_scroll_down(self, _event):
        if self.winfo_exists() and self.winfo_ismapped():
            self.canvas.yview_scroll(1, "units")


class InventoryApp:
    BG = "#0f172a"
    SIDEBAR = "#090e1a"
    ACCENT = "#6366f1"
    ACCENT_HOVER = "#4f46e5"
    TEXT = "#f1f5f9"
    MUTED = "#94a3b8"
    CARD = "#1e293b"
    BORDER = "#334155"
    SURFACE_ALT = "#263348"
    GREEN = "#4ade80"
    RED = "#f87171"
    AMBER = "#fbbf24"

    def __init__(self, root):
        self.root = root
        self.root.title("StockFlow - Inventory Stock Tracker")
        self.root.geometry("1180x760")
        self.root.minsize(620, 480)

        self.inventory = self.load_data()
        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")
        self.current_page = "dashboard"
        self.sidebar_compact = False
        self.tree = None

        self.setup_style()
        self.build_ui()
        self.root.bind("<Configure>", self.on_window_resize)
        self.refresh_all()
        self.show_dashboard()

    def load_data(self):
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        if DATA_FILE.exists():
            try:
                with DATA_FILE.open("r", encoding="utf-8") as file:
                    data = json.load(file)
                if isinstance(data, dict):
                    return data
            except (json.JSONDecodeError, OSError):
                messagebox.showwarning(
                    "Data file",
                    "Could not read inventory.json. Starting with sample data.",
                )
        return json.loads(json.dumps(SAMPLE_DATA))

    def save_data(self):
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        temp_file = DATA_FILE.with_suffix(".tmp")
        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(self.inventory, file, indent=4)
        temp_file.replace(DATA_FILE)
        self.status_var.set("Inventory saved successfully")

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background=self.CARD,
            fieldbackground=self.CARD,
            foreground=self.TEXT,
            rowheight=36,
            borderwidth=0,
            relief="flat",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=self.SURFACE_ALT,
            foreground=self.MUTED,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            borderwidth=0,
            padding=10,
        )
        style.map(
            "Treeview.Heading",
            background=[("active", self.BORDER)],
            foreground=[("active", self.TEXT)],
        )
        style.map(
            "Treeview",
            background=[("selected", "#312e81")],
            foreground=[("selected", "#ffffff")],
        )
        style.configure(
            "TCombobox",
            fieldbackground=self.BG,
            background=self.SURFACE_ALT,
            foreground=self.TEXT,
            arrowcolor=self.TEXT,
            bordercolor=self.BORDER,
            lightcolor=self.BORDER,
            darkcolor=self.BORDER,
            padding=8,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.BG)],
            foreground=[("readonly", self.TEXT)],
            selectbackground=[("readonly", self.BG)],
            selectforeground=[("readonly", self.TEXT)],
            bordercolor=[("focus", self.ACCENT)],
        )
        style.configure(
            "TEntry",
            fieldbackground=self.BG,
            foreground=self.TEXT,
            insertcolor=self.TEXT,
            bordercolor=self.BORDER,
            lightcolor=self.ACCENT,
            darkcolor=self.BORDER,
            padding=8,
        )
        style.map(
            "TEntry",
            bordercolor=[("focus", self.ACCENT)],
            fieldbackground=[("disabled", self.SURFACE_ALT)],
            foreground=[("disabled", self.MUTED)],
        )
        style.configure(
            "TScrollbar",
            background=self.BORDER,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.MUTED,
            relief="flat",
        )
        style.map(
            "TScrollbar",
            background=[("active", self.MUTED)],
        )
        self.root.option_add("*TCombobox*Listbox.background", self.CARD)
        self.root.option_add("*TCombobox*Listbox.foreground", self.TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", self.ACCENT)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

    def build_ui(self):
        self.root.configure(bg=self.BG)

        self.shell = tk.Frame(self.root, bg=self.BG)
        self.shell.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.shell, bg=self.SIDEBAR, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.brand = tk.Label(
            self.sidebar,
            text="STOCKFLOW",
            bg=self.SIDEBAR,
            fg="#f8fafc",
            font=("Segoe UI", 16, "bold"),
        )
        self.brand.pack(anchor="w", padx=18, pady=(25, 5))

        self.brand_subtitle = tk.Label(
            self.sidebar,
            text="WAREHOUSE MANAGEMENT",
            bg=self.SIDEBAR,
            fg="#818cf8",
            font=("Segoe UI", 8, "bold"),
        )
        self.brand_subtitle.pack(anchor="w", padx=20, pady=(0, 28))

        self.nav_buttons = []
        self.make_nav_button("Dashboard", self.show_dashboard)
        self.make_nav_button("Inventory", self.show_inventory)
        self.make_nav_button("Add product", self.add_product)
        self.make_nav_button("Stock movement", self.stock_movement)

        tk.Frame(self.sidebar, bg=self.BORDER, height=1).pack(
            fill="x", padx=16, pady=20
        )

        self.sidebar_status_title = tk.Label(
            self.sidebar,
            text="TRACKER STATUS",
            bg=self.SIDEBAR,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold"),
        )
        self.sidebar_status_title.pack(anchor="w", padx=20)

        self.sidebar_status = tk.Label(
            self.sidebar,
            text="Local storage active",
            bg=self.SIDEBAR,
            fg=self.GREEN,
            font=("Segoe UI", 9),
        )
        self.sidebar_status.pack(anchor="w", padx=20, pady=10)

        self.main = tk.Frame(self.shell, bg=self.BG)
        self.main.pack(side="left", fill="both", expand=True)

        self.header = tk.Frame(
            self.main,
            bg=self.CARD,
            height=66,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.header_title = tk.Label(
            self.header,
            text="Warehouse Overview",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Segoe UI", 16, "bold"),
        )
        self.header_title.pack(side="left", padx=22)

        self.header_subtitle = tk.Label(
            self.header,
            text="INVENTORY MANAGEMENT",
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold"),
        )
        self.header_subtitle.pack(side="right", padx=22)

        self.scroll_area = ScrollableFrame(self.main, bg=self.BG)
        self.scroll_area.pack(fill="both", expand=True)

        self.page = self.scroll_area.inner
        self.page.configure(padx=22, pady=22)

        self.footer = tk.Label(
            self.main,
            textvariable=self.status_var,
            bg=self.BG,
            fg=self.MUTED,
            anchor="w",
            font=("Segoe UI", 9),
        )
        self.footer.pack(fill="x", padx=22, pady=(4, 9))

    def make_nav_button(self, label, command):
        button = tk.Button(
            self.sidebar,
            text=label,
            command=command,
            anchor="w",
            bg=self.SIDEBAR,
            fg="#cbd5e1",
            activebackground=self.CARD,
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=18,
            pady=13,
            font=("Segoe UI", 10),
            cursor="hand2",
        )
        button.pack(fill="x", padx=10, pady=3)
        self.nav_buttons.append((button, label, command))

    def on_window_resize(self, event):
        if event.widget is not self.root:
            return
        width = self.root.winfo_width()
        compact = width < 850
        if compact != self.sidebar_compact:
            self.sidebar_compact = compact
            self.apply_sidebar_layout()
        if self.current_page == "dashboard":
            self.root.after_idle(self.refresh_dashboard_layout)

    def apply_sidebar_layout(self):
        # Keep navigation labels visible at every window size; no icon-only mode.
        if self.sidebar_compact:
            self.sidebar.configure(width=170)
            self.brand.configure(text="STOCKFLOW", font=("Segoe UI", 13, "bold"))
            self.brand.pack_configure(anchor="w", padx=12, pady=(22, 18))
            self.brand_subtitle.pack_forget()
            self.sidebar_status_title.pack_forget()
            self.sidebar_status.configure(text="Local storage active", anchor="w")
            self.sidebar_status.pack_configure(anchor="w", padx=12)
            for button, label, _command in self.nav_buttons:
                button.configure(text=label, anchor="w", padx=10,
                                 font=("Segoe UI", 9))
                button.pack_configure(padx=5, pady=4)
        else:
            self.sidebar.configure(width=220)
            self.brand.configure(text="STOCKFLOW", font=("Segoe UI", 16, "bold"))
            self.brand.pack_configure(anchor="w", padx=18, pady=(25, 5))
            self.brand_subtitle.pack(anchor="w", padx=20, pady=(0, 28))
            self.sidebar_status_title.pack(anchor="w", padx=20)
            self.sidebar_status.configure(text="Local storage active", anchor="w")
            self.sidebar_status.pack_configure(anchor="w", padx=20)
            for button, label, _command in self.nav_buttons:
                button.configure(text=label, anchor="w", padx=18,
                                 font=("Segoe UI", 10))
                button.pack_configure(padx=10, pady=3)

    def clear_page(self):
        for widget in self.page.winfo_children():
            widget.destroy()
        self.tree = None
        self.scroll_area.canvas.yview_moveto(0)

    def all_items(self):
        rows = []
        for aisle, bins in self.inventory.items():
            for bin_name, items in bins.items():
                for item_id, item in items.items():
                    rows.append(
                        {
                            "id": item_id,
                            "name": item.get("name", ""),
                            "quantity": int(item.get("quantity", 0)),
                            "threshold": int(item.get("threshold", 0)),
                            "aisle": aisle,
                            "bin": bin_name,
                        }
                    )
        return rows

    def refresh_all(self):
        self.refresh_dashboard_data()
        if self.tree is not None and self.tree.winfo_exists():
            self.populate_tree()

    def refresh_dashboard_data(self):
        items = self.all_items()
        self.total_products = len(items)
        self.total_units = sum(item["quantity"] for item in items)
        self.low_items = [
            item for item in items if item["quantity"] <= item["threshold"]
        ]

    def section_title(self, parent, title, subtitle=None):
        tk.Label(
            parent,
            text=title,
            bg=self.BG,
            fg=self.TEXT,
            font=("Segoe UI", 21, "bold"),
        ).pack(anchor="w")
        if subtitle:
            tk.Label(
                parent,
                text=subtitle,
                bg=self.BG,
                fg=self.MUTED,
                font=("Segoe UI", 10),
                wraplength=850,
                justify="left",
            ).pack(anchor="w", pady=(4, 18))

    def card(self, parent, title, value, subtitle, color):
        box = tk.Frame(
            parent,
            bg=self.CARD,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        box.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=4)
        tk.Label(
            box,
            text=title.upper(),
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=16, pady=(15, 5))
        tk.Label(
            box,
            text=str(value),
            bg=self.CARD,
            fg=color,
            font=("Segoe UI", 25, "bold"),
        ).pack(anchor="w", padx=16)
        tk.Label(
            box,
            text=subtitle,
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9),
            wraplength=220,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(2, 15))

    def show_dashboard(self):
        self.current_page = "dashboard"
        self.clear_page()
        self.refresh_dashboard_data()
        self.header_title.configure(text="Warehouse Overview")
        self.section_title(
            self.page,
            "Good to see you",
            "Here's what's happening in your warehouse today.",
        )

        self.refresh_dashboard_layout()

    def refresh_dashboard_layout(self):
        if self.current_page != "dashboard" or not self.page.winfo_exists():
            return
        for child in self.page.winfo_children():
            if getattr(child, "_dashboard_dynamic", False):
                child.destroy()

        width = max(self.root.winfo_width() - (290 if not self.sidebar_compact else 140), 300)
        card_area = tk.Frame(self.page, bg=self.BG)
        card_area._dashboard_dynamic = True
        card_area.pack(fill="x", pady=(0, 24))

        if width < 700:
            card_specs = [
                ("Products", self.total_products, "Unique inventory items", self.ACCENT),
                ("Units in stock", self.total_units, "Across all warehouse bins", self.GREEN),
                (
                    "Low-stock alerts",
                    len(self.low_items),
                    "Items at or below threshold",
                    self.RED if self.low_items else self.GREEN,
                ),
            ]
            for title, value, subtitle, color in card_specs:
                card = tk.Frame(
                    card_area,
                    bg=self.CARD,
                    highlightbackground=self.BORDER,
                    highlightthickness=1,
                )
                card.pack(fill="x", pady=5)
                tk.Label(card, text=title.upper(), bg=self.CARD, fg=self.MUTED,
                         font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(12, 3))
                tk.Label(card, text=str(value), bg=self.CARD, fg=color,
                         font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=16)
                tk.Label(card, text=subtitle, bg=self.CARD, fg=self.MUTED,
                         font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 12))
        else:
            self.card(card_area, "Products", self.total_products,
                      "Unique inventory items", self.ACCENT)
            self.card(card_area, "Units in stock", self.total_units,
                      "Across all warehouse bins", self.GREEN)
            self.card(
                card_area,
                "Low-stock alerts",
                len(self.low_items),
                "Items at or below threshold",
                self.RED if self.low_items else self.GREEN,
            )

        section = tk.Frame(self.page, bg=self.BG)
        section._dashboard_dynamic = True
        section.pack(fill="both", expand=True)

        tk.Label(
            section,
            text="Items needing attention",
            bg=self.BG,
            fg=self.TEXT,
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        if not self.low_items:
            tk.Label(
                section,
                text="All stock levels are healthy. No low-stock alerts.",
                bg=self.CARD,
                fg=self.GREEN,
                highlightbackground=self.BORDER,
                highlightthickness=1,
                padx=18,
                pady=22,
                font=("Segoe UI", 10),
            ).pack(fill="x")
        else:
            self.create_inventory_table(
                section,
                self.low_items,
                height=min(max(len(self.low_items), 3), 8),
            )

        add_button = tk.Button(
            self.page,
            text="Add a product",
            command=self.add_product,
            bg=self.ACCENT,
            fg="#ffffff",
            activebackground=self.ACCENT_HOVER,
            activeforeground="#ffffff",
            relief="flat",
            padx=18,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        add_button._dashboard_dynamic = True
        add_button.pack(anchor="w", pady=20)

    def show_inventory(self):
        self.current_page = "inventory"
        self.clear_page()
        self.header_title.configure(text="Inventory")
        self.section_title(
            self.page,
            "Inventory",
            "Browse, search and manage warehouse stock.",
        )

        toolbar = tk.Frame(self.page, bg=self.BG)
        toolbar.pack(fill="x", pady=(0, 12))

        search = ttk.Entry(toolbar, textvariable=self.search_var)
        search.pack(side="left", fill="x", expand=True, ipady=5)
        search.bind("<KeyRelease>", lambda _event: self.populate_tree())

        tk.Button(
            toolbar,
            text="Add product",
            command=self.add_product,
            bg=self.ACCENT,
            fg="#ffffff",
            activebackground=self.ACCENT_HOVER,
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=9,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            toolbar,
            text="Refresh",
            command=self.populate_tree,
            bg=self.SURFACE_ALT,
            fg=self.TEXT,
            activebackground=self.BORDER,
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=9,
            cursor="hand2",
        ).pack(side="right")

        table_holder = tk.Frame(
            self.page,
            bg=self.CARD,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        table_holder.pack(fill="both", expand=True)

        self.create_inventory_table(table_holder, self.all_items(), height=15, assign=True)

        actions = tk.Frame(self.page, bg=self.BG)
        actions.pack(fill="x", pady=12)
        self.action_button(actions, "Edit selected", self.edit_selected)
        self.action_button(actions, "Update stock", self.stock_movement)
        self.action_button(actions, "Delete selected", self.delete_selected, danger=True)

    def create_inventory_table(self, parent, items, height=10, assign=False):
        table_frame = tk.Frame(parent, bg=self.CARD)
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "name", "quantity", "threshold", "aisle", "bin")
        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=height,
        )
        headings = {
            "id": "ITEM ID",
            "name": "PRODUCT NAME",
            "quantity": "QUANTITY",
            "threshold": "LOW-STOCK LEVEL",
            "aisle": "AISLE",
            "bin": "BIN",
        }
        widths = {
            "id": 120,
            "name": 230,
            "quantity": 95,
            "threshold": 125,
            "aisle": 110,
            "bin": 100,
        }

        for column in columns:
            tree.heading(column, text=headings[column])
            tree.column(
                column,
                width=widths[column],
                minwidth=75 if column != "name" else 130,
                anchor="w",
                stretch=True,
            )

        tree.tag_configure("low", foreground=self.RED)
        vertical = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        horizontal = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)

        tree.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=(8, 0))
        vertical.grid(row=0, column=1, sticky="ns", padx=(0, 8), pady=(8, 0))
        horizontal.grid(row=1, column=0, sticky="ew", padx=(8, 0), pady=(0, 8))
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        for item in items:
            values = tuple(item[column] for column in columns)
            tag = "low" if item["quantity"] <= item["threshold"] else ""
            tree.insert("", "end", values=values, tags=(tag,))

        if assign:
            self.tree = tree
            tree.bind("<Double-1>", lambda _event: self.edit_selected())

        return tree

    def action_button(self, parent, text, command, danger=False):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg="#3f1d24" if danger else self.SURFACE_ALT,
            fg="#fca5a5" if danger else self.TEXT,
            activebackground="#5c232e" if danger else self.BORDER,
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=9,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        button.pack(side="left", padx=(0, 8), pady=3)

    def populate_tree(self):
        if self.tree is None or not self.tree.winfo_exists():
            return
        for row in self.tree.get_children():
            self.tree.delete(row)

        query = self.search_var.get().strip().lower()
        for item in self.all_items():
            haystack = " ".join(
                str(item[key]) for key in ("id", "name", "aisle", "bin")
            ).lower()
            if query and query not in haystack:
                continue
            values = tuple(
                item[key]
                for key in ("id", "name", "quantity", "threshold", "aisle", "bin")
            )
            tag = "low" if item["quantity"] <= item["threshold"] else ""
            self.tree.insert("", "end", values=values, tags=(tag,))

    def selected_item_id(self):
        if self.tree is None or not self.tree.winfo_exists():
            messagebox.showinfo("Select an item", "Open Inventory and select an item first.")
            return None
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select an item", "Please select an inventory item first.")
            return None
        return self.tree.item(selected[0], "values")[0]

    def locate_item(self, item_id):
        for aisle, bins in self.inventory.items():
            for bin_name, items in bins.items():
                if item_id in items:
                    return aisle, bin_name, items[item_id]
        return None

    def add_product(self):
        self.product_dialog()

    def edit_selected(self):
        item_id = self.selected_item_id()
        if not item_id:
            return
        found = self.locate_item(item_id)
        if found:
            self.product_dialog(item_id, found)

    def make_scrollable_dialog(self, dialog, width, height):
        dialog.geometry(f"{width}x{height}")
        dialog.minsize(320, 300)
        dialog.resizable(True, True)

        outer = tk.Frame(dialog, bg=self.CARD)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, bg=self.CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg=self.CARD)

        body_id = canvas.create_window((0, 0), window=body, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        body.bind(
            "<Configure>",
            lambda _event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(body_id, width=event.width),
        )

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return body

    def product_dialog(self, item_id=None, found=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit product" if item_id else "Add product")
        dialog.configure(bg=self.CARD)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.update_idletasks()
        body = self.make_scrollable_dialog(dialog, 460, 590)

        tk.Label(
            body,
            text="Edit product" if item_id else "Add new product",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Segoe UI", 17, "bold"),
        ).pack(anchor="w", padx=25, pady=(22, 5))
        tk.Label(
            body,
            text="Enter the product and warehouse location details.",
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9),
            wraplength=390,
            justify="left",
        ).pack(anchor="w", padx=25, pady=(0, 15))

        values = {
            "Item ID": item_id or "",
            "Product name": found[2]["name"] if found else "",
            "Quantity": str(found[2]["quantity"]) if found else "0",
            "Minimum stock level": str(found[2]["threshold"]) if found else "5",
            "Aisle": found[0] if found else "Aisle A",
            "Bin": found[1] if found else "Bin 01",
        }

        entries = {}
        for label, value in values.items():
            tk.Label(
                body,
                text=label,
                bg=self.CARD,
                fg=self.TEXT,
                font=("Segoe UI", 9, "bold"),
            ).pack(anchor="w", padx=25, pady=(8, 3))
            entry = ttk.Entry(body)
            entry.pack(padx=25, fill="x", ipady=4)
            entry.insert(0, value)
            entries[label] = entry
            if item_id and label == "Item ID":
                entry.configure(state="disabled")

        def save():
            new_id = entries["Item ID"].get().strip()
            name = entries["Product name"].get().strip()
            aisle = entries["Aisle"].get().strip()
            bin_name = entries["Bin"].get().strip()

            try:
                quantity = int(entries["Quantity"].get())
                threshold = int(entries["Minimum stock level"].get())
                if quantity < 0 or threshold < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid number",
                    "Quantity and minimum stock level must be non-negative whole numbers.",
                    parent=dialog,
                )
                return

            if not new_id or not name or not aisle or not bin_name:
                messagebox.showerror(
                    "Missing details",
                    "Please complete all fields.",
                    parent=dialog,
                )
                return

            if not item_id and self.locate_item(new_id):
                messagebox.showerror(
                    "Duplicate ID",
                    "That item ID already exists.",
                    parent=dialog,
                )
                return

            if item_id:
                old = self.locate_item(item_id)
                if old:
                    old_aisle, old_bin, _ = old
                    del self.inventory[old_aisle][old_bin][item_id]
                    if not self.inventory[old_aisle][old_bin]:
                        del self.inventory[old_aisle][old_bin]
                    if not self.inventory[old_aisle]:
                        del self.inventory[old_aisle]

            self.inventory.setdefault(aisle, {}).setdefault(bin_name, {})[new_id] = {
                "name": name,
                "quantity": quantity,
                "threshold": threshold,
            }

            self.save_data()
            dialog.destroy()
            self.refresh_all()
            if self.current_page == "inventory":
                self.populate_tree()
            elif self.current_page == "dashboard":
                self.show_dashboard()

            if quantity <= threshold:
                messagebox.showwarning(
                    "Low-stock alert",
                    f"{name} has {quantity} units. Minimum level is {threshold}.",
                )

        tk.Button(
            body,
            text="Save product",
            command=save,
            bg=self.ACCENT,
            fg="#ffffff",
            activebackground=self.ACCENT_HOVER,
            activeforeground="#ffffff",
            relief="flat",
            padx=18,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(anchor="w", padx=25, pady=22)

    def delete_selected(self):
        item_id = self.selected_item_id()
        if not item_id:
            return
        found = self.locate_item(item_id)
        if not found:
            return

        if messagebox.askyesno(
            "Delete product",
            f"Delete {found[2]['name']} ({item_id})?",
        ):
            aisle, bin_name, _ = found
            del self.inventory[aisle][bin_name][item_id]
            if not self.inventory[aisle][bin_name]:
                del self.inventory[aisle][bin_name]
            if not self.inventory[aisle]:
                del self.inventory[aisle]
            self.save_data()
            self.refresh_all()
            self.populate_tree()

    def stock_movement(self):
        item_id = None
        if self.tree is not None and self.tree.winfo_exists():
            selected = self.tree.selection()
            if selected:
                item_id = self.tree.item(selected[0], "values")[0]

        if not self.all_items():
            messagebox.showinfo("No inventory", "Add a product before updating stock.")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Update stock")
        dialog.configure(bg=self.CARD)
        dialog.transient(self.root)
        dialog.grab_set()
        body = self.make_scrollable_dialog(dialog, 430, 430)

        tk.Label(
            body,
            text="Stock movement",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Segoe UI", 17, "bold"),
        ).pack(anchor="w", padx=24, pady=(22, 16))

        tk.Label(body, text="Product", bg=self.CARD, fg=self.TEXT).pack(
            anchor="w", padx=24
        )
        choices = {
            f"{item['id']} - {item['name']}": item["id"]
            for item in self.all_items()
        }
        selected_label = next(
            (key for key, value in choices.items() if value == item_id),
            next(iter(choices), ""),
        )
        product_var = tk.StringVar(value=selected_label)
        ttk.Combobox(
            body,
            textvariable=product_var,
            values=list(choices),
            state="readonly",
        ).pack(padx=24, fill="x", pady=(5, 14))

        tk.Label(body, text="Movement", bg=self.CARD, fg=self.TEXT).pack(
            anchor="w", padx=24
        )
        movement_var = tk.StringVar(value="Add stock")
        ttk.Combobox(
            body,
            textvariable=movement_var,
            values=["Add stock", "Remove stock"],
            state="readonly",
        ).pack(padx=24, fill="x", pady=(5, 14))

        tk.Label(body, text="Quantity", bg=self.CARD, fg=self.TEXT).pack(
            anchor="w", padx=24
        )
        quantity_entry = ttk.Entry(body)
        quantity_entry.pack(padx=24, fill="x", pady=(5, 14))
        quantity_entry.insert(0, "1")

        def apply():
            key = product_var.get()
            if key not in choices:
                messagebox.showerror(
                    "Select product", "Please select a product.", parent=dialog
                )
                return

            try:
                amount = int(quantity_entry.get())
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid quantity",
                    "Enter a whole number greater than zero.",
                    parent=dialog,
                )
                return

            product_id = choices[key]
            found = self.locate_item(product_id)
            if not found:
                return

            current = int(found[2]["quantity"])
            new_quantity = (
                current + amount
                if movement_var.get() == "Add stock"
                else current - amount
            )
            if new_quantity < 0:
                messagebox.showerror(
                    "Insufficient stock",
                    "You cannot remove more units than are currently available.",
                    parent=dialog,
                )
                return

            found[2]["quantity"] = new_quantity
            self.save_data()
            dialog.destroy()
            self.refresh_all()

            if self.current_page == "inventory":
                self.populate_tree()
            elif self.current_page == "dashboard":
                self.show_dashboard()

            if new_quantity <= found[2]["threshold"]:
                messagebox.showwarning(
                    "Low-stock alert",
                    f"{found[2]['name']} now has {new_quantity} units. "
                    f"Minimum level is {found[2]['threshold']}.",
                )
            else:
                messagebox.showinfo(
                    "Stock updated", f"New stock quantity: {new_quantity}"
                )

        tk.Button(
            body,
            text="Apply movement",
            command=apply,
            bg=self.ACCENT,
            fg="#ffffff",
            activebackground=self.ACCENT_HOVER,
            activeforeground="#ffffff",
            relief="flat",
            padx=18,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(anchor="w", padx=24, pady=12)


def main():
    root = tk.Tk()
    InventoryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
