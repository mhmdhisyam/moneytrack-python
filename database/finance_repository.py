"""Operasi data untuk ringkasan keuangan (dashboard).

Query di sini bersifat read-only (agregasi) dan selalu difilter per user_id
untuk menjaga isolasi data.

Catatan backend: fungsi khas Access seperti ``Nz`` dan ``IIf`` TIDAK tersedia
lewat driver ODBC (hanya ada di aplikasi Access). Karena itu agregasi dihitung
dengan query ``SUM``/``COUNT`` standar agar compatible dengan Access dan
SQLite sekaligus.
"""

from __future__ import annotations

from database.connection import CONNECTION_ERRORS, Row, get_connection


def _sum_amount(conn, user_id: int, category_type: str) -> int:
    """Jumlahkan nominal transaksi user untuk satu tipe kategori."""
    cursor = conn.execute(
        """
        SELECT SUM(t.amount) AS total
        FROM transactions AS t
        INNER JOIN categories AS c ON c.id = t.category_id
        WHERE t.user_id = ? AND c.type = ?;
        """,
        (user_id, category_type),
    )
    row = cursor.fetchone()
    if row is None or row["total"] is None:
        # SUM tanpa baris mengembalikan NULL -> perlakukan sebagai 0.
        return 0
    return int(row["total"])


def get_financial_summary(user_id: int) -> Row:
    """Hitung ringkasan keuangan milik satu user.

    Returns:
        Row dengan kolom: total_income, total_expense, transaction_count.
    """
    try:
        with get_connection() as conn:
            total_income = _sum_amount(conn, user_id, "Income")
            total_expense = _sum_amount(conn, user_id, "Expense")

            count_row = conn.execute(
                """
                SELECT COUNT(*) AS count
                FROM transactions AS t
                INNER JOIN categories AS c ON c.id = t.category_id
                WHERE t.user_id = ?;
                """,
                (user_id,),
            ).fetchone()
            transaction_count = int(count_row["count"]) if count_row is not None else 0

            return Row(
                ("total_income", "total_expense", "transaction_count"),
                (total_income, total_expense, transaction_count),
            )
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil ringkasan keuangan: {exc}") from exc
