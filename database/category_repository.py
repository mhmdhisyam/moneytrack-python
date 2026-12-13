"""Operasi data untuk tabel categories.

Kategori dipakai sebagai pilihan saat input transaksi dan filter.
"""

from __future__ import annotations

from typing import Optional

from database.connection import CONNECTION_ERRORS, Row, get_connection


def get_all_categories() -> list[Row]:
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
            return cursor.fetchall()
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil daftar kategori: {exc}") from exc


def get_category_by_id(category_id: int) -> Optional[Row]:
    """Ambil satu kategori berdasarkan ID."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, name, type FROM categories WHERE id = ?;",
                (category_id,),
            )
            return cursor.fetchone()
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil kategori: {exc}") from exc
