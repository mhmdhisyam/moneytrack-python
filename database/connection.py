"""Koneksi SQLite terpusat untuk MoneyTrack.

Tanggung jawab modul ini hanya satu: menyediakan koneksi database
yang sudah dikonfigurasi dengan aman (foreign keys ON, row_factory).
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

# Path DB ditentukan relatif terhadap file ini, bukan working directory.
# Jadi aplikasi tetap menemukan DB yang sama meski dijalankan dari folder mana pun.
DB_PATH = Path(__file__).resolve().parent.parent / "moneytrack.db"


def get_connection() -> sqlite3.Connection:
    """Buat dan kembalikan koneksi SQLite dengan pengaturan aman.

    Returns:
        sqlite3.Connection: koneksi aktif dengan foreign_keys=ON dan Row factory.

    Raises:
        RuntimeError: jika koneksi gagal dibuka.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        # Row factory: akses kolom bisa pakai nama (row["username"]), lebih mudah dibaca.
        conn.row_factory = sqlite3.Row
        # Wajib di SQLite: foreign key default-nya OFF, jadi harus dinyalakan per koneksi.
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn
    except sqlite3.Error as e:
        # Bungkus error agar lapisan pemanggil mendapat pesan yang jelas.
        raise RuntimeError(f"Gagal membuka koneksi database: {e}") from e
