"""Helper styling untuk UI Tkinter/ttk MoneyTrack.

Tujuan: memberi tampilan yang konsisten (warna, font, spacing) tanpa
menambah dependency eksternal.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# Palet warna sederhana.
COLORS = {
    "bg": "#F3F6FB",
    "surface": "#FFFFFF",
    "surface_alt": "#F8FAFC",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "text": "#1F2937",
    "muted": "#6B7280",
    "border": "#DCE3EE",
    "success": "#16A34A",
    "danger": "#DC2626",
}


def apply_theme(root: tk.Misc) -> None:
    """Terapkan tema dasar ke aplikasi."""
    style = ttk.Style(root)
    # 'clam' paling mudah dikustomisasi lintas platform.
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    root.configure(bg=COLORS["bg"])

    default_font = ("Segoe UI", 10)
    heading_font = ("Segoe UI", 20, "bold")
    subheading_font = ("Segoe UI", 11, "bold")

    style.configure(".", font=default_font, background=COLORS["bg"], foreground=COLORS["text"])
    style.configure("TFrame", background=COLORS["bg"])
    style.configure("Card.TFrame", background=COLORS["surface"])
    style.configure("Alt.TFrame", background=COLORS["surface_alt"])

    style.configure("TLabel", background=COLORS["bg"], foreground=COLORS["text"])
    style.configure("Card.TLabel", background=COLORS["surface"], foreground=COLORS["text"])
    style.configure("Muted.TLabel", background=COLORS["bg"], foreground=COLORS["muted"])
    style.configure("CardMuted.TLabel", background=COLORS["surface"], foreground=COLORS["muted"])
    style.configure("Title.TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=heading_font)
    style.configure("CardTitle.TLabel", background=COLORS["surface"], foreground=COLORS["text"], font=("Segoe UI", 18, "bold"))
    style.configure("Section.TLabel", background=COLORS["surface"], foreground=COLORS["text"], font=subheading_font)

    style.configure("TEntry", padding=6)
    style.configure("TCombobox", padding=5)

    style.configure(
        "Primary.TButton",
        font=("Segoe UI", 10, "bold"),
        padding=(12, 8),
        background=COLORS["primary"],
        foreground="#FFFFFF",
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", COLORS["primary_hover"]), ("pressed", COLORS["primary_hover"])],
        foreground=[("disabled", "#E5E7EB")],
    )

    style.configure("Secondary.TButton", padding=(10, 7))
    style.configure("Danger.TButton", padding=(10, 7), foreground=COLORS["danger"])

    style.configure("TLabelframe", background=COLORS["surface"], bordercolor=COLORS["border"], padding=10)
    style.configure("TLabelframe.Label", background=COLORS["surface"], foreground=COLORS["muted"], font=("Segoe UI", 9, "bold"))

    style.configure(
        "Treeview",
        background="#FFFFFF",
        fieldbackground="#FFFFFF",
        foreground=COLORS["text"],
        rowheight=28,
        bordercolor=COLORS["border"],
        lightcolor=COLORS["border"],
        darkcolor=COLORS["border"],
    )
    style.configure(
        "Treeview.Heading",
        font=("Segoe UI", 9, "bold"),
        background="#EEF2F7",
        foreground=COLORS["text"],
        relief="flat",
    )
    style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", COLORS["text"])])


def style_listbox(listbox: tk.Listbox) -> None:
    """Style Listbox agar selaras dengan tema (untuk widget non-ttk)."""
    listbox.configure(
        bg="#FFFFFF",
        fg=COLORS["text"],
        selectbackground="#DBEAFE",
        selectforeground=COLORS["text"],
        highlightthickness=1,
        highlightbackground=COLORS["border"],
        highlightcolor=COLORS["primary"],
        relief="flat",
        bd=0,
        font=("Consolas", 10),
        activestyle="none",
    )
