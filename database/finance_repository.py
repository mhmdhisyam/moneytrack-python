"""Operasi data untuk ringkasan keuangan (dashboard).

Query di sini bersifat read-only (agregasi) dan selalu difilter per user_id
untuk menjaga isolasi data.
"""

from __future__ import annotations

import sqlite3

from database.connection import get_connection


def get_financial_summary(user_id: int) -> sqlite3.Row:
    """Hitung ringkasan keuangan milik satu user.

    Returns:
        Row dengan kolom: total_income, total_expense, transaction_count.
    """
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN c.type = 'Income' THEN t.amount ELSE 0 END), 0) AS total_income,
                    COALESCE(SUM(CASE WHEN c.type = 'Expense' THEN t.amount ELSE 0 END), 0) AS total_expense,
                    COUNT(*) AS transaction_count
                FROM transactions t
                JOIN categories c ON c.id = t.category_id
                WHERE t.user_id = ?;
                """,
                (user_id,),
            )
            row = cursor.fetchone()
            if row is None:
                # Seharusnya tidak terjadi untuk query agregasi, tapi tetap aman.
                raise RuntimeError("Ringkasan keuangan tidak tersedia.")
            return row
    except (sqlite3.Error, RuntimeError) as e:
        raise RuntimeError(f"Gagal mengambil ringkasan keuangan: {e}") from e
