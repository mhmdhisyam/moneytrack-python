"""Operasi data (CRUD) untuk tabel transactions.

Semua query transaksi WAJIB memfilter user_id untuk menjaga isolasi data:
user hanya boleh mengakses transaksinya sendiri.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from database.connection import (
    CONNECTION_ERRORS,
    INTEGRITY_ERRORS,
    Row,
    get_connection,
)

# Query dasar dengan JOIN agar UI mendapat nama & tipe kategori sekaligus.
_BASE_SELECT = """
    SELECT
        t.id,
        t.user_id,
        t.category_id,
        c.name AS category_name,
        c.type AS category_type,
        t.amount,
        t.description,
        t.transaction_date,
        t.created_at
    FROM transactions AS t
    INNER JOIN categories AS c ON c.id = t.category_id
"""


def _now() -> str:
    """Timestamp lokal dengan format yang sama di SQLite maupun Access."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _wildcard() -> str:
    """Karakter wildcard LIKE.

    Lewat ODBC, Access maupun SQLite sama-sama memakai wildcard ANSI ``%``.
    (``*`` hanya berlaku di UI Access, bukan di driver ODBC.)
    """
    return "%"


def create_transaction(
    user_id: int,
    category_id: int,
    amount: int,
    description: str,
    transaction_date: str,
) -> int:
    """Simpan transaksi baru milik user dan kembalikan ID-nya."""
    try:
        with get_connection() as conn:
            return conn.insert(
                """
                INSERT INTO transactions
                    (user_id, category_id, amount, description,
                     transaction_date, created_at)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (
                    user_id,
                    category_id,
                    amount,
                    description,
                    transaction_date,
                    _now(),
                ),
            )
    except INTEGRITY_ERRORS as exc:
        # Bisa terjadi bila category_id/user_id tidak valid (FK).
        raise ValueError("Kategori atau user tidak valid.") from exc
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal menyimpan transaksi: {exc}") from exc


def get_transactions(
    user_id: int,
    *,
    keyword: str = "",
    category_id: Optional[int] = None,
) -> list[Row]:
    """Ambil daftar transaksi milik user, dengan opsi cari & filter kategori.

    Args:
        user_id: ID user pemilik transaksi (wajib, untuk isolasi data).
        keyword: kata kunci pencarian pada deskripsi/kategori (opsional).
        category_id: filter kategori (opsional).
    """
    try:
        query = _BASE_SELECT + " WHERE t.user_id = ?"
        params: list[object] = [user_id]

        if category_id is not None:
            query += " AND t.category_id = ?"
            params.append(category_id)

        if keyword:
            # LIKE dengan parameterized query tetap aman (bukan string concat).
            wildcard = _wildcard()
            like = f"{wildcard}{keyword}{wildcard}"
            query += " AND (t.description LIKE ? OR c.name LIKE ?)"
            params.extend([like, like])

        query += " ORDER BY t.transaction_date DESC, t.id DESC;"

        with get_connection() as conn:
            cursor = conn.execute(query, tuple(params))
            return cursor.fetchall()
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil daftar transaksi: {exc}") from exc


def get_transaction_by_id(transaction_id: int, user_id: int) -> Optional[Row]:
    """Ambil satu transaksi milik user berdasarkan ID transaksi."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                _BASE_SELECT + " WHERE t.id = ? AND t.user_id = ?;",
                (transaction_id, user_id),
            )
            return cursor.fetchone()
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil transaksi: {exc}") from exc


def update_transaction(
    transaction_id: int,
    user_id: int,
    category_id: int,
    amount: int,
    description: str,
    transaction_date: str,
) -> bool:
    """Perbarui transaksi milik user. Return True jika ada baris yang berubah."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE transactions
                SET category_id = ?, amount = ?, description = ?, transaction_date = ?
                WHERE id = ? AND user_id = ?;
                """,
                (category_id, amount, description, transaction_date, transaction_id, user_id),
            )
            return cursor.rowcount > 0
    except INTEGRITY_ERRORS as exc:
        raise ValueError("Kategori tidak valid.") from exc
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal memperbarui transaksi: {exc}") from exc


def delete_transaction(transaction_id: int, user_id: int) -> bool:
    """Hapus transaksi milik user. Return True jika ada baris yang terhapus."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM transactions WHERE id = ? AND user_id = ?;",
                (transaction_id, user_id),
            )
            return cursor.rowcount > 0
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal menghapus transaksi: {exc}") from exc
