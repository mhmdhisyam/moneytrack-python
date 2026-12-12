"""Layar dashboard keuangan (Tkinter/ttk).

Menampilkan ringkasan keuangan user yang sedang login:
- total pemasukan
- total pengeluaran
- saldo (income - expense)
- jumlah transaksi
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from modules import authentication, finance
from modules.authentication import AuthError
from modules.utils import format_rupiah
from ui.styles import COLORS


class DashboardFrame(ttk.Frame):
    """Frame dashboard ringkasan keuangan."""

    def __init__(self, master: tk.Misc, app) -> None:
        super().__init__(master, style="TFrame", padding=8)
        self.app = app
        self._build_ui()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)

        header = ttk.Frame(self, style="Card.TFrame", padding=18)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Dashboard", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        self.welcome_label = ttk.Label(header, text="", style="CardMuted.TLabel")
        self.welcome_label.grid(row=1, column=0, sticky="w", pady=(4, 0))

        actions = ttk.Frame(header, style="Card.TFrame")
        actions.grid(row=0, column=1, rowspan=2, sticky="e")
        ttk.Button(actions, text="Kelola Transaksi", style="Primary.TButton", command=self.app.show_transactions).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(actions, text="Refresh", style="Secondary.TButton", command=self.refresh_summary).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Logout", style="Secondary.TButton", command=self._on_logout).pack(side="left")

        cards = ttk.Frame(self, style="TFrame")
        cards.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        for i in range(4):
            cards.columnconfigure(i, weight=1, uniform="cards")

        self.income_value = self._metric_card(cards, 0, "Total Pemasukan", "Rp 0", COLORS["success"])
        self.expense_value = self._metric_card(cards, 1, "Total Pengeluaran", "Rp 0", COLORS["danger"])
        self.balance_value = self._metric_card(cards, 2, "Saldo", "Rp 0", COLORS["primary"])
        self.count_value = self._metric_card(cards, 3, "Jumlah Transaksi", "0", COLORS["text"])

        note_card = ttk.Frame(self, style="Card.TFrame", padding=16)
        note_card.grid(row=2, column=0, sticky="ew", pady=(16, 0))
        ttk.Label(note_card, text="Catatan", style="Section.TLabel").pack(anchor="w")
        self.note_label = ttk.Label(
            note_card,
            text="Saldo = Total Pemasukan - Total Pengeluaran",
            style="CardMuted.TLabel",
        )
        self.note_label.pack(anchor="w", pady=(6, 0))

    def _metric_card(self, parent: ttk.Frame, column: int, title: str, value: str, color: str) -> tk.Label:
        card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 10, 0))
        ttk.Label(card, text=title, style="CardMuted.TLabel").pack(anchor="w")
        value_label = tk.Label(
            card,
            text=value,
            bg=COLORS["surface"],
            fg=color,
            font=("Segoe UI", 18, "bold"),
        )
        value_label.pack(anchor="w", pady=(8, 0))
        return value_label

    def on_show(self) -> None:
        """Dipanggil saat frame ditampilkan untuk me-refresh data session & ringkasan."""
        self._refresh_welcome()
        self.refresh_summary()

    def _refresh_welcome(self) -> None:
        user = authentication.get_current_user()
        username = user["username"] if user else "-"
        self.welcome_label.config(text=f"Selamat datang, {username}. Berikut ringkasan keuangan Anda.")

    def refresh_summary(self) -> None:
        """Ambil ringkasan terbaru dari modul finance."""
        try:
            summary = finance.get_dashboard_summary()
        except AuthError as e:
            messagebox.showerror("Sesi", str(e))
            self.app.show_login()
            return
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memuat ringkasan: {e}")
            return

        self.income_value.config(text=format_rupiah(summary["total_income"]))
        self.expense_value.config(text=format_rupiah(summary["total_expense"]))
        self.balance_value.config(text=format_rupiah(summary["balance"]))
        self.count_value.config(text=str(summary["transaction_count"]))
        self.note_label.config(text="Saldo = Total Pemasukan - Total Pengeluaran. Gunakan 'Kelola Transaksi' untuk menambah data.")

    def _on_logout(self) -> None:
        if not messagebox.askyesno("Logout", "Yakin ingin logout?"):
            return
        try:
            authentication.logout()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal logout: {e}")
            return
        messagebox.showinfo("Logout", "Anda telah logout.")
        self.app.show_login()
