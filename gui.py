"""BankEase black-and-gold Tkinter interface."""
import tkinter as tk
from tkinter import ttk, messagebox
from concurrent.futures import ThreadPoolExecutor
from banking import (
    list_accounts, get_balance, get_transactions,
    deposit, withdraw, transfer, BankingError
)

BG = "#101114"
PANEL = "#1A1C21"
PANEL2 = "#22252B"
GOLD = "#D6AD55"
GOLD_LIGHT = "#F0D58E"
WHITE = "#F4F4F4"
MUTED = "#A5A8B0"
GREEN = "#69C58A"
RED = "#E47D7D"

class BankEaseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BankEase | Banking Application")
        self.root.geometry("1120x760")
        self.root.minsize(980, 680)
        self.root.configure(bg=BG)
        self.executor = ThreadPoolExecutor(max_workers=6)
        self.account_map = {}
        self._style()
        self._build_header()
        self._build_tabs()
        self.refresh_all()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL2, foreground=MUTED,
                        padding=(18, 10), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", GOLD)],
                  foreground=[("selected", BG)])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=WHITE, rowheight=30, borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background=PANEL2, foreground=GOLD_LIGHT,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#51452D")])

    def _build_header(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 14))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        tk.Label(brand, text="✦  BANKEASE", bg=BG, fg=GOLD,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(brand, text="SMART • SIMPLE • SECURE BANKING",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(2, 0))
        tk.Label(header, text="OPERATING SYSTEMS PROJECT  |  CSC304A",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="right", pady=12)

    def _build_tabs(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=26, pady=(0, 22))
        self.dashboard = tk.Frame(self.tabs, bg=BG)
        self.transactions_tab = tk.Frame(self.tabs, bg=BG)
        self.tabs.add(self.dashboard, text="  Dashboard  ")
        self.tabs.add(self.transactions_tab, text="  Transactions  ")
        self._build_dashboard()
        self._build_transactions()

    def _card(self, parent, title, value, subtitle=""):
        card = tk.Frame(parent, bg=PANEL, highlightbackground="#343840",
                        highlightthickness=1, padx=18, pady=15)
        tk.Label(card, text=title.upper(), bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        value_label = tk.Label(card, text=value, bg=PANEL, fg=GOLD_LIGHT,
                               font=("Segoe UI", 20, "bold"))
        value_label.pack(anchor="w", pady=(7, 2))
        tk.Label(card, text=subtitle, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")
        return card, value_label

    def _build_dashboard(self):
        top = tk.Frame(self.dashboard, bg=BG)
        top.pack(fill="x", pady=(18, 14))
        card_specs = [
            ("Total funds across demo accounts", "₹0.00", "Combined balance of all sample customers"),
            ("Active accounts", "0", "Demo customer accounts"),
            ("Transactions recorded", "0", "Stored in the SQLite database"),
        ]
        value_labels = []
        for i, (title, value, subtitle) in enumerate(card_specs):
            card, value_label = self._card(top, title, value, subtitle)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 9, 0))
            top.grid_columnconfigure(i, weight=1)
            value_labels.append(value_label)
        self.total_label, self.accounts_label, self.transactions_label = value_labels

        body = tk.Frame(self.dashboard, bg=BG)
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg=PANEL, padx=18, pady=16)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = tk.Frame(body, bg=PANEL, padx=18, pady=16)
        right.pack(side="left", fill="y", padx=(10, 0))
        tk.Label(left, text="CUSTOMER ACCOUNTS", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))
        self.accounts_tree = self._tree(left, ("account", "customer", "balance"),
                                        ("Account ID", "Customer", "Balance"))
        self.accounts_tree.pack(fill="both", expand=True)
        tk.Label(right, text="QUICK TRANSACTION", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))
        self.account_var = tk.StringVar()
        self.account_combo = ttk.Combobox(right, textvariable=self.account_var,
                                          state="readonly", width=25)
        self._field(right, "Select account", self.account_combo)
        self.amount_var = tk.StringVar()
        self._field(right, "Amount (₹)", self._entry(right, self.amount_var))
        self.destination_var = tk.StringVar()
        self.destination_combo = ttk.Combobox(right, textvariable=self.destination_var,
                                               state="readonly", width=23)
        self._field(right, "Transfer to (for transfer)", self.destination_combo)
        self._action_button(right, "Deposit", lambda: self._run_transaction("deposit"))
        self._action_button(right, "Withdraw", lambda: self._run_transaction("withdraw"))
        self._action_button(right, "Transfer", lambda: self._run_transaction("transfer"))
        self._action_button(right, "Check balance", self._check_balance, outline=True)
        tk.Label(right, text="Sample customer accounts are ready to use.",
                 bg=PANEL, fg=MUTED, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(12, 0))

    def _build_transactions(self):
        frame = tk.Frame(self.transactions_tab, bg=PANEL, padx=18, pady=18)
        frame.pack(fill="both", expand=True, pady=18)
        heading = tk.Frame(frame, bg=PANEL)
        heading.pack(fill="x", pady=(0, 12))
        tk.Label(heading, text="TRANSACTION HISTORY", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self._small_button(heading, "Refresh", self.refresh_transactions).pack(side="right")
        self.history_tree = self._tree(
            frame, ("id", "account", "type", "amount", "details", "time"),
            ("ID", "Account", "Type", "Amount", "Details", "Date / Time")
        )
        self.history_tree.pack(fill="both", expand=True)

    def _tree(self, parent, columns, headings):
        tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col, heading in zip(columns, headings):
            tree.heading(col, text=heading)
            tree.column(col, width=125 if col not in ("details", "time") else 220,
                        anchor="w")
        return tree

    def _field(self, parent, label, widget):
        tk.Label(parent, text=label, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(8, 4))
        widget.pack(fill="x")

    def _entry(self, parent, variable):
        return tk.Entry(parent, textvariable=variable, bg=PANEL2, fg=WHITE,
                        insertbackground=GOLD, relief="flat",
                        font=("Segoe UI", 10), width=25)

    def _button(self, parent, text, command, outline=False):
        return tk.Button(parent, text=text, command=command,
                         bg=PANEL2 if outline else GOLD,
                         fg=GOLD_LIGHT if outline else BG,
                         activebackground=GOLD_LIGHT, activeforeground=BG,
                         relief="flat", bd=0, padx=13, pady=9,
                         font=("Segoe UI", 9, "bold"), cursor="hand2")

    def _action_button(self, parent, text, command, outline=False):
        self._button(parent, text, command, outline).pack(fill="x", pady=(8, 0))

    def _small_button(self, parent, text, command):
        return self._button(parent, text, command, outline=True)

    def _selected_account(self):
        value = self.account_var.get()
        if not value:
            raise BankingError("Select an account first.")
        return int(value.split(" | ")[0])

    def _run_transaction(self, kind):
        try:
            account_id = self._selected_account()
            amount = float(self.amount_var.get())
            if kind == "deposit":
                balance = deposit(account_id, amount)
                message = f"Deposit successful. New balance: ₹{balance:,.2f}"
            elif kind == "withdraw":
                balance = withdraw(account_id, amount)
                message = f"Withdrawal successful. New balance: ₹{balance:,.2f}"
            else:
                destination = self.destination_var.get()
                if not destination:
                    raise BankingError("Select a destination account.")
                destination_id = int(destination.split(" | ")[0])
                source_balance, destination_balance = transfer(account_id, destination_id, amount)
                message = (f"Transfer successful.\nYour balance: ₹{source_balance:,.2f}\n"
                           f"Receiver balance: ₹{destination_balance:,.2f}")
            self.amount_var.set("")
            self.refresh_all()
            messagebox.showinfo("BankEase", message)
        except (ValueError, BankingError) as exc:
            messagebox.showerror("Transaction not completed", str(exc))

    def _check_balance(self):
        try:
            account_id = self._selected_account()
            balance = get_balance(account_id)
            messagebox.showinfo("Balance enquiry", f"Available balance: ₹{balance:,.2f}")
        except BankingError as exc:
            messagebox.showerror("BankEase", str(exc))

    def refresh_all(self):
        accounts = list_accounts()
        self.account_map = {a["account_id"]: a for a in accounts}
        options = [f'{a["account_id"]} | {a["customer_name"]}' for a in accounts]
        self.account_combo["values"] = options
        self.destination_combo["values"] = options
        if options and not self.account_var.get():
            self.account_var.set(options[0])
        if len(options) > 1 and not self.destination_var.get():
            self.destination_var.set(options[1])
        for item in self.accounts_tree.get_children():
            self.accounts_tree.delete(item)
        total = 0
        for account in accounts:
            total += account["balance"]
            self.accounts_tree.insert("", "end", values=(
                account["account_id"], account["customer_name"],
                f'₹{account["balance"]:,.2f}'
            ))
        self.total_label.configure(text=f"₹{total:,.2f}")
        self.accounts_label.configure(text=str(len(accounts)))
        self.refresh_transactions()
        self.transactions_label.configure(text=str(len(get_transactions(100000))))

    def refresh_transactions(self):
        if not hasattr(self, "history_tree"):
            return
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        for row in get_transactions():
            self.history_tree.insert("", "end", values=(
                row["transaction_id"], row["account_id"], row["transaction_type"],
                f'₹{row["amount"]:,.2f}', row["details"], row["transaction_time"]
            ))

    def close(self):
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()
