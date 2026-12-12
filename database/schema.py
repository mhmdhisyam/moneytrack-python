"""Definisi skema database dan seeding data awal MoneyTrack.

Modul ini bertanggung jawab membuat tabel dan mengisi data awal (kategori).
Aman dipanggil berulang kali (idempotent).
"""

from __future__ import annotations

import sqlite3

from database.connection import get_connection

# Kategori default sesuai spesifikasi MVP.
# "Lainnya" disediakan untuk kedua tipe agar user tetap bisa mencatat
# transaksi di luar kategori utama.
DEFAULT_CATEGORIES: list[tuple[str, str]] = [
    ("Makanan", "Expense"),
    ("Transportasi", "Expense"),
    ("Pendidikan", "Expense"),
    ("Hiburan", "Expense"),
    ("Kesehatan", "Expense"),
    ("Gaji/Uang Saku", "Income"),
    ("Lainnya", "Expense"),
    ("Lainnya", "Income"),
]


def init_db() -> None:
    """Buat tabel (jika belum ada) dan isi data awal kategori.

    Raises:
        RuntimeError: jika inisialisasi database gagal.
    """
    try:
        # Context manager: commit otomatis jika sukses, rollback jika ada exception.
        with get_connection() as conn:
            cursor = conn.cursor()
            _create_tables(cursor)
            _seed_categories(cursor)
    except (sqlite3.Error, RuntimeError) as e:
        raise RuntimeError(f"Gagal inisialisasi database: {e}") from e


def _create_tables(cursor: sqlite3.Cursor) -> None:
    """Buat tabel users, categories, dan transactions."""
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    NOT NULL UNIQUE,
            password_hash TEXT    NOT NULL,
            created_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS categories (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT    NOT NULL,
            type TEXT    NOT NULL CHECK (type IN ('Income', 'Expense'))
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id          INTEGER NOT NULL,
            category_id      INTEGER NOT NULL,
            amount           INTEGER NOT NULL CHECK (amount >= 0),
            description      TEXT    NOT NULL DEFAULT '',
            transaction_date TEXT    NOT NULL,
            created_at       TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (user_id)     REFERENCES users(id)      ON DELETE CASCADE,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
        );
        """
    )


def _seed_categories(cursor: sqlite3.Cursor) -> None:
    """Isi kategori default sekali saja (idempotent).

    Dilewati jika tabel categories sudah berisi data, agar tidak duplikat
    saat init_db() dipanggil lagi di startup berikutnya.
    """
    cursor.execute("SELECT COUNT(*) AS count FROM categories;")
    row = cursor.fetchone()
    if row is None or row["count"] > 0:
        return

    # Parameterized query (executemany dengan placeholder ?) — aman dari SQL injection
    # dan menjadi pola standar untuk semua query di proyek ini.
    cursor.executemany(
        "INSERT INTO categories (name, type) VALUES (?, ?);",
        DEFAULT_CATEGORIES,
    )
