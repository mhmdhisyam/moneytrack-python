"""Layar registrasi (Tkinter/ttk).

Tanggung jawab file ini hanya UI:
- menampilkan form registrasi,
- memanggil modul authentication untuk membuat akun,
- menampilkan pesan error/sukses.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from modules import authentication
from modules.authentication import AuthError
from ui.styles import COLORS


class RegisterFrame(ttk.Frame):
    """Frame registrasi yang ditampilkan di window utama."""

    def __init__(self, master: tk.Misc, app) -> None:
        super().__init__(master, style="TFrame", padding=20)
        self.app = app
        self._build_ui()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        card = ttk.Frame(self, style="Card.TFrame", padding=28)
        card.grid(row=0, column=0)
        card.columnconfigure(0, weight=1)

        ttk.Label(card, text="Buat Akun", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            card,
            text="Daftar akun MoneyTrack baru untuk mulai mencatat keuangan.",
            style="CardMuted.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 18))

        ttk.Label(card, text="Username", style="Card.TLabel").grid(row=2, column=0, sticky="w")
        self.username_entry = ttk.Entry(card, width=36)
        self.username_entry.grid(row=3, column=0, sticky="ew", pady=(4, 12))

        ttk.Label(card, text="Password", style="Card.TLabel").grid(row=4, column=0, sticky="w")
        self.password_entry = ttk.Entry(card, width=36, show="•")
        self.password_entry.grid(row=5, column=0, sticky="ew", pady=(4, 12))

        ttk.Label(card, text="Konfirmasi Password", style="Card.TLabel").grid(row=6, column=0, sticky="w")
        self.confirm_entry = ttk.Entry(card, width=36, show="•")
        self.confirm_entry.grid(row=7, column=0, sticky="ew", pady=(4, 18))

        ttk.Button(card, text="Daftar", style="Primary.TButton", command=self._on_register).grid(
            row=8, column=0, sticky="ew"
        )
        ttk.Button(
            card,
            text="Sudah punya akun? Masuk",
            style="Secondary.TButton",
            command=self.app.show_login,
        ).grid(row=9, column=0, sticky="ew", pady=(10, 0))

        hint = tk.Label(
            card,
            text="Password minimal 6 karakter. Username: huruf/angka/underscore.",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
        )
        hint.grid(row=10, column=0, sticky="w", pady=(14, 0))

        self.confirm_entry.bind("<Return>", lambda _event: self._on_register())
        self.username_entry.focus_set()

    def _clear_form(self) -> None:
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.confirm_entry.delete(0, tk.END)
        self.username_entry.focus_set()

    def _on_register(self) -> None:
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        try:
            authentication.register(username, password, confirm)
        except AuthError as e:
            messagebox.showerror("Register gagal", str(e))
            return
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
            return

        messagebox.showinfo("Sukses", "Akun berhasil dibuat. Silakan login.")
        self._clear_form()
        self.app.show_login()
