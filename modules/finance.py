"""Modul keuangan: perhitungan ringkasan saldo/income/expense.

Modul ini mengambil data agregasi dari repository lalu membentuk hasil
yang siap dipakai UI. Tidak ada SQL dan tidak ada kode Tkinter di sini.
"""

from __future__ import annotations

from database import finance_repository
from modules.authentication import require_login


def get_dashboard_summary() -> dict:
    """Ambil ringkasan keuangan untuk user yang sedang login.

    Returns:
        dict berisi total_income, total_expense, balance, transaction_count.
    """
    user = require_login()
    row = finance_repository.get_financial_summary(user["id"])

    total_income = int(row["total_income"])
    total_expense = int(row["total_expense"])
    transaction_count = int(row["transaction_count"])

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": total_income - total_expense,
        "transaction_count": transaction_count,
    }
