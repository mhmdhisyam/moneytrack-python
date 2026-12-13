"""Migrasi data MoneyTrack dari SQLite (moneytrack.db) ke Microsoft Access.

Jalankan di Windows, setelah ``pyodbc`` dan "Microsoft Access Database Engine"
terpasang:

    python tools/migrate_sqlite_to_access.py

Hasilnya adalah file ``moneytrack.accdb`` di root proyek (atau di lokasi yang
ditentukan environment variable ``MONEYTRACK_DB``).

Catatan:
- ID lama dipertahankan supaya relasi transaksi -> user/kategori tetap utuh.
- Skrip bersifat idempotent: data di tabel tujuan dikosongkan dulu, lalu
  diisi ulang dari SQLite.
"""

from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

# Paksa backend Access SEBELUM modul database diimpor, karena backend dibaca
# saat import.
os.environ.setdefault("DB_BACKEND", "access")

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database.connection import DB_PATH, get_connection  # noqa: E402
from database.schema import init_db  # noqa: E402

SQLITE_PATH = Path(os.environ.get("SQLITE_SOURCE", BASE_DIR / "moneytrack.db"))


def _read_sqlite() -> dict[str, list[sqlite3.Row]]:
    if not SQLITE_PATH.exists():
        raise SystemExit(f"File SQLite tidak ditemukan: {SQLITE_PATH}")

    conn = sqlite3.connect(str(SQLITE_PATH))
    conn.row_factory = sqlite3.Row
    try:
        return {
            "users": conn.execute(
                "SELECT id, username, password_hash, created_at FROM users ORDER BY id;"
            ).fetchall(),
            "categories": conn.execute(
                "SELECT id, name, type FROM categories ORDER BY id;"
            ).fetchall(),
            "transactions": conn.execute(
                "SELECT id, user_id, category_id, amount, description, "
                "transaction_date, created_at FROM transactions ORDER BY id;"
            ).fetchall(),
        }
    finally:
        conn.close()


def _migrate(data: dict[str, list[sqlite3.Row]]) -> None:
    init_db(seed_categories=False)

    with get_connection() as conn:
        # Kosongkan target (urutan: anak dulu, baru induk).
        conn.execute("DELETE FROM transactions;")
        conn.execute("DELETE FROM categories;")
        conn.execute("DELETE FROM users;")

        for row in data["users"]:
            conn.execute(
                "INSERT INTO users (id, username, password_hash, created_at) "
                "VALUES (?, ?, ?, ?);",
                (
                    int(row["id"]),
                    str(row["username"]),
                    str(row["password_hash"]),
                    str(row["created_at"]),
                ),
            )

        for row in data["categories"]:
            conn.execute(
                "INSERT INTO categories (id, name, type) VALUES (?, ?, ?);",
                (int(row["id"]), str(row["name"]), str(row["type"])),
            )

        for row in data["transactions"]:
            conn.execute(
                "INSERT INTO transactions "
                "(id, user_id, category_id, amount, description, "
                " transaction_date, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?);",
                (
                    int(row["id"]),
                    int(row["user_id"]),
                    int(row["category_id"]),
                    int(row["amount"]),
                    str(row["description"] or ""),
                    str(row["transaction_date"]),
                    str(row["created_at"]),
                ),
            )


def _verify(expected: dict[str, int]) -> None:
    with get_connection() as conn:
        for table, count in expected.items():
            cursor = conn.execute(f"SELECT COUNT(*) AS count FROM {table};")
            row = cursor.fetchone()
            actual = int(row["count"]) if row is not None else 0
            status = "OK" if actual == count else "BEDA"
            print(f"  {table:<12} SQLite={count:<5} Access={actual:<5} [{status}]")


def main() -> None:
    data = _read_sqlite()
    expected = {table: len(rows) for table, rows in data.items()}

    print(f"Sumber  : {SQLITE_PATH}")
    print(f"Tujuan  : {DB_PATH}")
    print("Menyalin data...")
    _migrate(data)
    print("Verifikasi jumlah baris:")
    _verify(expected)
    print("Selesai. Buka file .accdb dengan Microsoft Access untuk memeriksa.")


if __name__ == "__main__":
    main()
