"""Operasi data untuk tabel categories.

Kategori dipakai sebagai pilihan saat input transaksi dan filter.
"""

from __future__ import annotations

import sqlite3

from database.connection import get_connection


def get_all_categories() -> list[sqlite3.Row]:
    """Ambil semua kategori, diurutkan berdasarkan tipe lalu nama."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, name, type
                FROM categories
                ORDER BY type DESC, name ASC;
                """
            )
            return list(cursor.fetchall())
    except (sqlite3.Error, RuntimeError) as e:
        raise RuntimeError(f"Gagal mengambil daftar kategori: {e}") from e


def get_category_by_id(category_id: int) -> sqlite3.Row | None:
    """Ambil satu kategori berdasarkan ID."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, name, type FROM categories WHERE id = ?;",
                (category_id,),
            )
            return cursor.fetchone()
    except (sqlite3.Error, RuntimeError) as e:
        raise RuntimeError(f"Gagal mengambil kategori: {e}") from e
