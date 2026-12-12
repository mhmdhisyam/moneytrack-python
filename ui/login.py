"""Layar login (Tkinter/ttk).

Tanggung jawab file ini hanya UI:
- menampilkan form login,
- memanggil modul authentication untuk proses login,
- menampilkan pesan error/sukses.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from modules import authentication
from modules.authentication import AuthError
from ui.styles import COLORS


class LoginFrame(ttk.Frame):
    """Frame login yang ditampilkan di window utama."""

    def __init__(self, master: tk.Misc, app) -> None:
        super().__init__(master, style="TFrame", padding=20)
        self.app = app
        self._build_ui()

    def _build_ui(self) -> None:
        # Wrapper agar card berada di tengah.
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        card = ttk.Frame(self, style="Card.TFrame", padding=28)
        card.grid(row=0, column=0)
        card.columnconfigure(0, weight=1)

        ttk.Label(card, text="MoneyTrack", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            card,
            text="Kelola keuangan pribadi dengan rapi dan sederhana.",
            style="CardMuted.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 18))

        ttk.Label(card, text="Username", style="Card.TLabel").grid(row=2, column=0, sticky="w")
        self.username_entry = ttk.Entry(card, width=36)
        self.username_entry.grid(row=3, column=0, sticky="ew", pady=(4, 12))

        ttk.Label(card, text="Password", style="Card.TLabel").grid(row=4, column=0, sticky="w")
        self.password_entry = ttk.Entry(card, width=36, show="•")
        self.password_entry.grid(row=5, column=0, sticky="ew", pady=(4, 18))

        self.login_btn = ttk.Button(card, text="Masuk", style="Primary.TButton", command=self._on_login)
        self.login_btn.grid(row=6, column=0, sticky="ew")

        ttk.Button(
            card,
            text="Belum punya akun? Daftar",
            style="Secondary.TButton",
            command=self.app.show_register,
        ).grid(row=7, column=0, sticky="ew", pady=(10, 0))

        hint = tk.Label(
            card,
            text="Tip: gunakan username & password yang sudah didaftarkan.",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
        )
        hint.grid(row=8, column=0, sticky="w", pady=(14, 0))

        self.password_entry.bind("<Return>", lambda _event: self._on_login())
        self.username_entry.focus_set()

    def _on_login(self) -> None:
        username = self.username_entry.get()
        password = self.password_entry.get()

        try:
            user = authentication.login(username, password)
        except AuthError as e:
            messagebox.showerror("Login gagal", str(e))
            return
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
            return

        messagebox.showinfo("Sukses", f"Selamat datang, {user['username']}!")
        self.app.show_dashboard()
