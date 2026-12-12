"""Titik masuk utama aplikasi MoneyTrack.

Menjalankan aplikasi desktop Tkinter dan mengatur navigasi antar layar.
Phase 1: init DB. Phase 2: login/register/logout + session.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from database.schema import init_db
from ui.dashboard import DashboardFrame
from ui.login import LoginFrame
from ui.register import RegisterFrame
from ui.styles import apply_theme
from ui.transactions import TransactionsFrame


class MoneyTrackApp(tk.Tk):
    """Window utama yang mengelola perpindahan antar layar (frame)."""

    def __init__(self) -> None:
        super().__init__()
        self.title("MoneyTrack - Manajemen Keuangan Pribadi")
        self.geometry("980x620")
        self.minsize(860, 560)
        apply_theme(self)
        self._center_window()

    def _center_window(self) -> None:
        """Posisikan window di tengah layar (best effort)."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

        # Container tempat semua frame ditaruh.
        self.container = ttk.Frame(self, padding=16)
        self.container.pack(fill="both", expand=True)

        self._current_frame: tk.Frame | None = None
        self.show_login()

    def _show_frame(self, frame: tk.Frame) -> None:
        """Ganti frame yang sedang ditampilkan."""
        if self._current_frame is not None:
            self._current_frame.destroy()
        self._current_frame = frame
        self._current_frame.pack(fill="both", expand=True)

        # Beberapa frame punya hook on_show() untuk refresh data.
        on_show = getattr(self._current_frame, "on_show", None)
        if callable(on_show):
            on_show()

    def show_login(self) -> None:
        self._show_frame(LoginFrame(self.container, self))

    def show_register(self) -> None:
        self._show_frame(RegisterFrame(self.container, self))

    def show_dashboard(self) -> None:
        self._show_frame(DashboardFrame(self.container, self))

    def show_transactions(self) -> None:
        self._show_frame(TransactionsFrame(self.container, self))


def main() -> None:
    """Inisialisasi database lalu jalankan aplikasi."""
    try:
        init_db()
    except Exception as e:
        # Jika DB gagal diinisialisasi, tampilkan error lalu hentikan aplikasi.
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Gagal memulai MoneyTrack", str(e))
        root.destroy()
        return

    app = MoneyTrackApp()
    app.mainloop()


if __name__ == "__main__":
    main()
