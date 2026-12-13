"""Definisi skema database dan seeding data awal MoneyTrack.

Modul ini membuat tabel untuk backend yang sedang aktif (Access atau SQLite)
lalu mengisi kategori default. Aman dipanggil berulang kali (idempotent).
"""

from __future__ import annotations

from database.connection import (
    CONNECTION_ERRORS,
    Cursor,
    get_connection,
    is_access,
)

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


def init_db(*, seed_categories: bool = True) -> None:
    """Buat tabel (jika belum ada) dan isi data awal kategori.

    Args:
        seed_categories: False untuk melewati seeding (dipakai skrip migrasi
            yang ingin menyalin data apa adanya).

    Raises:
        RuntimeError: jika inisialisasi database gagal.
    """
    try:
        # DDL di Access sebaiknya dijalankan tanpa transaksi eksplisit.
        with get_connection(autocommit=True) as conn:
            cursor = conn.cursor()
            _create_tables(cursor)
            if seed_categories:
                _seed_categories(cursor)
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal inisialisasi database: {exc}") from exc


def _create_tables(cursor: Cursor) -> None:
    """Buat tabel users, categories, dan transactions sesuai backend."""
    if is_access():
        _create_tables_access(cursor)
    else:
        _create_tables_sqlite(cursor)


def _create_tables_sqlite(cursor: Cursor) -> None:
    """Skema SQLite (dipertahankan untuk pengembangan di Linux/macOS)."""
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


def _create_tables_access(cursor: Cursor) -> None:
    """Skema Microsoft Access (ACE).

    Perbedaan utama dibanding SQLite:
    - ``AUTOINCREMENT`` -> ``COUNTER``
    - ``TEXT`` wajib berukuran, mis. ``TEXT(255)``
    - Tidak ada ``CREATE TABLE IF NOT EXISTS`` -> cek lewat metadata
    - Tidak ada ``CHECK`` dan ``ON DELETE`` -> validasi dilakukan di layer
      ``modules/`` (amount, kategori, dan pemilik data selalu dicek di sana)
    - Tidak ada default ``datetime('now')`` -> ``created_at`` diisi dari Python
    """
    if not cursor.table_exists("users"):
        cursor.execute(
            """
            CREATE TABLE users (
                id            COUNTER PRIMARY KEY,
                username      TEXT(30)  NOT NULL,
                password_hash TEXT(255) NOT NULL,
                created_at    TEXT(19)  NOT NULL
            );
            """
        )
        cursor.execute(
            "CREATE UNIQUE INDEX idx_users_username ON users (username);"
        )

    if not cursor.table_exists("categories"):
        cursor.execute(
            """
            CREATE TABLE categories (
                id   COUNTER PRIMARY KEY,
                name TEXT(50) NOT NULL,
                type TEXT(10) NOT NULL
            );
            """
        )

    if not cursor.table_exists("transactions"):
        cursor.execute(
            """
            CREATE TABLE transactions (
                id               COUNTER PRIMARY KEY,
                user_id          INTEGER NOT NULL,
                category_id      INTEGER NOT NULL,
                amount           INTEGER NOT NULL,
                description      TEXT(255) NOT NULL,
                transaction_date TEXT(10)  NOT NULL,
                created_at       TEXT(19)  NOT NULL
            );
            """
        )


def _seed_categories(cursor: Cursor) -> None:
    """Isi kategori default sekali saja (idempotent).

    Dilewati jika tabel categories sudah berisi data, agar tidak duplikat
    saat init_db() dipanggil lagi di startup berikutnya.
    """
    cursor.execute("SELECT COUNT(*) AS count FROM categories;")
    row = cursor.fetchone()
    if row is None or int(row["count"]) > 0:
        return

    # Parameterized query (executemany dengan placeholder ?) — aman dari SQL injection
    # dan menjadi pola standar untuk semua query di proyek ini.
    cursor.executemany(
        "INSERT INTO categories (name, type) VALUES (?, ?);",
        DEFAULT_CATEGORIES,
    )
