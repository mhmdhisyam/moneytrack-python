"""Layar manajemen transaksi (Tkinter/ttk).

Fitur:
- daftar transaksi (Listbox)
- tambah, edit, hapus
- cari (keyword) dan filter kategori

UI ini tidak berisi SQL; semua operasi lewat modules.transaction.
"""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from modules import transaction
from modules.authentication import AuthError
from modules.transaction import TransactionError
from modules.utils import format_rupiah
from ui.styles import COLORS, style_listbox


class TransactionsFrame(ttk.Frame):
    """Frame CRUD transaksi."""

    def __init__(self, master: tk.Misc, app) -> None:
        super().__init__(master, style="TFrame", padding=8)
        self.app = app
        self._categories: list[dict] = []
        self._category_labels: list[str] = []
        self._label_to_category_id: dict[str, int] = {}
        self._transactions: list[dict] = []  # index sejajar dengan Listbox
        self._selected_transaction_id: int | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        header = ttk.Frame(self, style="Card.TFrame", padding=16)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Manajemen Transaksi", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Tambah, edit, hapus, cari, dan filter transaksi Anda.",
            style="CardMuted.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))
        ttk.Button(header, text="Kembali ke Dashboard", style="Secondary.TButton", command=self.app.show_dashboard).grid(
            row=0, column=1, rowspan=2, sticky="e"
        )

        # --- Area filter/cari ---
        filter_bar = ttk.Frame(self, style="Card.TFrame", padding=12)
        filter_bar.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        filter_bar.columnconfigure(1, weight=1)
        filter_bar.columnconfigure(3, weight=1)

        ttk.Label(filter_bar, text="Cari", style="Card.TLabel").grid(row=0, column=0, sticky="w")
        self.search_entry = ttk.Entry(filter_bar)
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=(8, 12))

        ttk.Label(filter_bar, text="Kategori", style="Card.TLabel").grid(row=0, column=2, sticky="w")
        self.filter_var = tk.StringVar(value="Semua Kategori")
        self.filter_menu = ttk.Combobox(filter_bar, textvariable=self.filter_var, state="readonly", values=["Semua Kategori"])
        self.filter_menu.grid(row=0, column=3, sticky="ew", padx=(8, 12))

        ttk.Button(filter_bar, text="Terapkan", style="Primary.TButton", command=self.refresh_transactions).grid(row=0, column=4)
        ttk.Button(filter_bar, text="Reset", style="Secondary.TButton", command=self._reset_filter).grid(row=0, column=5, padx=(8, 0))

        # --- Listbox daftar transaksi ---
        list_card = ttk.Frame(self, style="Card.TFrame", padding=12)
        list_card.grid(row=2, column=0, sticky="nsew", pady=(12, 0))
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(1, weight=1)

        list_header = ttk.Frame(list_card, style="Card.TFrame")
        list_header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        list_header.columnconfigure(0, weight=1)
        ttk.Label(list_header, text="Daftar Transaksi", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.count_label = ttk.Label(list_header, text="0 transaksi", style="CardMuted.TLabel")
        self.count_label.grid(row=0, column=1, sticky="e")

        list_frame = tk.Frame(list_card, bg=COLORS["surface"])
        list_frame.grid(row=1, column=0, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        self.listbox = tk.Listbox(list_frame, height=12, activestyle="none", exportselection=False)
        style_listbox(self.listbox)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        self.listbox.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.listbox.bind("<<ListboxSelect>>", lambda _e: self._on_select())

        # --- Form input ---
        form = ttk.LabelFrame(self, text="Form Transaksi", padding=12)
        form.grid(row=3, column=0, sticky="ew", pady=(12, 0))
        for col in (1, 3):
            form.columnconfigure(col, weight=1)

        ttk.Label(form, text="Tanggal (YYYY-MM-DD)").grid(row=0, column=0, sticky="w", pady=4)
        self.date_entry = ttk.Entry(form)
        self.date_entry.grid(row=0, column=1, sticky="ew", pady=4, padx=(8, 16))

        ttk.Label(form, text="Kategori").grid(row=0, column=2, sticky="w", pady=4)
        self.category_var = tk.StringVar(value="")
        self.category_menu = ttk.Combobox(form, textvariable=self.category_var, state="readonly", values=[])
        self.category_menu.grid(row=0, column=3, sticky="ew", pady=4, padx=(8, 0))

        ttk.Label(form, text="Nominal (Rp)").grid(row=1, column=0, sticky="w", pady=4)
        self.amount_entry = ttk.Entry(form)
        self.amount_entry.grid(row=1, column=1, sticky="ew", pady=4, padx=(8, 16))

        ttk.Label(form, text="Deskripsi").grid(row=1, column=2, sticky="w", pady=4)
        self.desc_entry = ttk.Entry(form)
        self.desc_entry.grid(row=1, column=3, sticky="ew", pady=4, padx=(8, 0))

        # --- Tombol aksi ---
        actions = ttk.Frame(self, style="TFrame")
        actions.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        ttk.Button(actions, text="Tambah", style="Primary.TButton", command=self._on_add).pack(side="left")
        ttk.Button(actions, text="Update", style="Secondary.TButton", command=self._on_update).pack(side="left", padx=8)
        ttk.Button(actions, text="Hapus", style="Secondary.TButton", command=self._on_delete).pack(side="left")
        ttk.Button(actions, text="Bersihkan Form", style="Secondary.TButton", command=self.clear_form).pack(side="left", padx=8)

        self.status_label = ttk.Label(self, text="", style="Muted.TLabel")
        self.status_label.grid(row=5, column=0, sticky="w", pady=(10, 0))

    def on_show(self) -> None:
        """Dipanggil saat frame ditampilkan."""
        self._load_categories()
        self.clear_form(set_today=True)
        self.refresh_transactions()

    def _load_categories(self) -> None:
        try:
            self._categories = transaction.get_categories()
        except (TransactionError, AuthError) as e:
            messagebox.showerror("Error", str(e))
            self._categories = []
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memuat kategori: {e}")
            self._categories = []

        self._category_labels = [self._format_category_label(c) for c in self._categories]
        self._label_to_category_id = {
            self._format_category_label(c): c["id"] for c in self._categories
        }

        self.category_menu["values"] = self._category_labels
        if self._category_labels:
            self.category_var.set(self._category_labels[0])
        else:
            self.category_var.set("")

        filter_values = ["Semua Kategori", *self._category_labels]
        self.filter_menu["values"] = filter_values
        self.filter_var.set("Semua Kategori")

    def _format_category_label(self, category: dict) -> str:
        return f"{category['name']} ({category['type']})"

    def _get_selected_filter_category_id(self) -> int | None:
        label = self.filter_var.get()
        if not label or label == "Semua Kategori":
            return None
        return self._label_to_category_id.get(label)

    def _get_form_category_id(self) -> int | None:
        return self._label_to_category_id.get(self.category_var.get())

    def refresh_transactions(self) -> None:
        keyword = self.search_entry.get().strip()
        category_id = self._get_selected_filter_category_id()
        try:
            self._transactions = transaction.list_transactions(keyword=keyword, category_id=category_id)
        except AuthError as e:
            messagebox.showerror("Sesi", str(e))
            self.app.show_login()
            return
        except (TransactionError, RuntimeError) as e:
            messagebox.showerror("Error", str(e))
            return
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memuat transaksi: {e}")
            return

        self.listbox.delete(0, tk.END)
        for tx in self._transactions:
            sign = "+" if tx["category_type"] == "Income" else "-"
            desc = tx["description"] or "-"
            line = (
                f"{tx['transaction_date']}  |  {tx['category_name']:<14}  |  "
                f"{sign}{format_rupiah(tx['amount']):>12}  |  {desc}"
            )
            self.listbox.insert(tk.END, line)

        count = len(self._transactions)
        self.count_label.config(text=f"{count} transaksi")
        if not self._transactions:
            self.status_label.config(text="Belum ada transaksi. Tambahkan transaksi pertama Anda.")
            return
        self.status_label.config(text=f"Menampilkan {count} transaksi. Pilih item untuk edit/hapus.")

    def _reset_filter(self) -> None:
        self.search_entry.delete(0, tk.END)
        self.filter_var.set("Semua Kategori")
        self.refresh_transactions()

    def _on_select(self) -> None:
        selection = self.listbox.curselection()
        if not selection:
            return
        index = int(selection[0])
        if index < 0 or index >= len(self._transactions):
            return
        tx = self._transactions[index]
        self._selected_transaction_id = tx["id"]

        # Isi form dengan data transaksi terpilih agar mudah diedit.
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, tx["transaction_date"])

        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, str(tx["amount"]))

        self.desc_entry.delete(0, tk.END)
        self.desc_entry.insert(0, tx["description"])

        label = self._format_category_label(
            {"name": tx["category_name"], "type": tx["category_type"]}
        )
        if label in self._label_to_category_id:
            self.category_var.set(label)

    def clear_form(self, set_today: bool = False) -> None:
        self._selected_transaction_id = None
        self.date_entry.delete(0, tk.END)
        if set_today:
            self.date_entry.insert(0, date.today().isoformat())
        self.amount_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        if self._category_labels:
            self.category_var.set(self._category_labels[0])
        self.listbox.selection_clear(0, tk.END)

    def _on_add(self) -> None:
        try:
            transaction.create_transaction(
                category_id=self._get_form_category_id(),
                amount_text=self.amount_entry.get(),
                description=self.desc_entry.get(),
                transaction_date=self.date_entry.get(),
            )
        except (TransactionError, AuthError) as e:
            messagebox.showerror("Gagal menambah transaksi", str(e))
            return
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
            return

        messagebox.showinfo("Sukses", "Transaksi berhasil ditambahkan.")
        self.clear_form(set_today=True)
        self.refresh_transactions()

    def _on_update(self) -> None:
        if self._selected_transaction_id is None:
            messagebox.showwarning("Pilih transaksi", "Pilih transaksi dari daftar terlebih dahulu.")
            return
        try:
            transaction.update_transaction(
                self._selected_transaction_id,
                category_id=self._get_form_category_id(),
                amount_text=self.amount_entry.get(),
                description=self.desc_entry.get(),
                transaction_date=self.date_entry.get(),
            )
        except (TransactionError, AuthError) as e:
            messagebox.showerror("Gagal memperbarui transaksi", str(e))
            return
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
            return

        messagebox.showinfo("Sukses", "Transaksi berhasil diperbarui.")
        self.clear_form(set_today=True)
        self.refresh_transactions()

    def _on_delete(self) -> None:
        if self._selected_transaction_id is None:
            messagebox.showwarning("Pilih transaksi", "Pilih transaksi dari daftar terlebih dahulu.")
            return
        if not messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus transaksi ini?"):
            return
        try:
            transaction.delete_transaction(self._selected_transaction_id)
        except (TransactionError, AuthError) as e:
            messagebox.showerror("Gagal menghapus transaksi", str(e))
            return
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
            return

        messagebox.showinfo("Sukses", "Transaksi berhasil dihapus.")
        self.clear_form(set_today=True)
        self.refresh_transactions()
