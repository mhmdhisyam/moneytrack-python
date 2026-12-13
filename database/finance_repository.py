"""Operasi data untuk ringkasan keuangan (dashboard).

Query di sini bersifat read-only (agregasi) dan selalu difilter per user_id
untuk menjaga isolasi data.
"""

from __future__ import annotations

from database.connection import CONNECTION_ERRORS, Row, get_connection, is_access


def _summary_query() -> str:
    """Query agregasi sesuai dialek backend yang aktif.

    Access tidak mengenal ``CASE WHEN`` dan ``COALESCE``; padanannya adalah
    ``IIf`` dan ``Nz``.
    """
    if is_access():
        return """
            SELECT
                Nz(SUM(IIf(c.type = 'Income', t.amount, 0)), 0) AS total_income,
                Nz(SUM(IIf(c.type = 'Expense', t.amount, 0)), 0) AS total_expense,
                COUNT(*) AS transaction_count
            FROM transactions AS t
            INNER JOIN categories AS c ON c.id = t.category_id
            WHERE t.user_id = ?;
        """

    return """
        SELECT
            COALESCE(SUM(CASE WHEN c.type = 'Income' THEN t.amount ELSE 0 END), 0) AS total_income,
            COALESCE(SUM(CASE WHEN c.type = 'Expense' THEN t.amount ELSE 0 END), 0) AS total_expense,
            COUNT(*) AS transaction_count
        FROM transactions AS t
        INNER JOIN categories AS c ON c.id = t.category_id
        WHERE t.user_id = ?;
    """


def get_financial_summary(user_id: int) -> Row:
    """Hitung ringkasan keuangan milik satu user.

    Returns:
        Row dengan kolom: total_income, total_expense, transaction_count.
    """
    try:
        with get_connection() as conn:
            cursor = conn.execute(_summary_query(), (user_id,))
            row = cursor.fetchone()
            if row is None:
                # Seharusnya tidak terjadi untuk query agregasi, tapi tetap aman.
                raise RuntimeError("Ringkasan keuangan tidak tersedia.")
            return row
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil ringkasan keuangan: {exc}") from exc
