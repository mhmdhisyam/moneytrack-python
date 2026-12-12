"""Modul transaksi: validasi dan logika bisnis CRUD transaksi.

Tanggung jawab:
- Memastikan user sudah login (isolasi data).
- Memvalidasi input (amount Rupiah integer, tanggal, kategori, deskripsi).
- Memanggil repository database (tanpa SQL di sini).

Tidak ada kode Tkinter di modul ini.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from database import category_repository, transaction_repository
from modules.authentication import require_login
from modules.utils import format_rupiah


class TransactionError(ValueError):
    """Kesalahan validasi/logika transaksi yang aman ditampilkan ke user."""


def _parse_amount(amount_text: str) -> int:
    """Ubah input nominal Rupiah menjadi integer >= 0.

    Menerima input seperti "15000", "15.000", "Rp 15.000".
    Disimpan sebagai INTEGER Rupiah (tanpa desimal) sesuai spesifikasi.
    """
    raw = amount_text.strip()
    if not raw:
        raise TransactionError("Nominal tidak boleh kosong.")

    # Ambil hanya digit agar input seperti "Rp 15.000" tetap diterima.
    digits = "".join(ch for ch in raw if ch.isdigit())
    if not digits:
        raise TransactionError("Nominal harus berupa angka Rupiah (contoh: 15000).")

    # Tolak input yang mengandung karakter aneh selain pemisah umum.
    allowed = set("0123456789.,Rp rp ")
    if any(ch not in allowed for ch in raw):
        raise TransactionError("Nominal mengandung karakter tidak valid.")

    amount = int(digits)
    if amount <= 0:
        raise TransactionError("Nominal harus lebih dari 0.")
    if amount > 2_147_483_647:
        raise TransactionError("Nominal terlalu besar.")
    return amount


def _validate_date(date_text: str) -> str:
    """Validasi tanggal format YYYY-MM-DD dan kembalikan string normalisasi."""
    raw = date_text.strip()
    if not raw:
        raise TransactionError("Tanggal tidak boleh kosong.")
    try:
        parsed = datetime.strptime(raw, "%Y-%m-%d")
    except ValueError as e:
        raise TransactionError("Format tanggal harus YYYY-MM-DD (contoh: 2026-12-12).") from e
    return parsed.strftime("%Y-%m-%d")


def _normalize_description(description: str) -> str:
    desc = (description or "").strip()
    if len(desc) > 200:
        raise TransactionError("Deskripsi maksimal 200 karakter.")
    return desc


def _validate_category(category_id: object) -> int:
    """Pastikan category_id valid dan benar-benar ada di database."""
    if category_id is None or str(category_id).strip() == "":
        raise TransactionError("Kategori wajib dipilih.")
    try:
        cid = int(category_id)
    except (TypeError, ValueError) as e:
        raise TransactionError("Kategori tidak valid.") from e

    category = category_repository.get_category_by_id(cid)
    if category is None:
        raise TransactionError("Kategori tidak ditemukan.")
    return cid


def get_categories() -> list[dict]:
    """Ambil daftar kategori untuk ditampilkan di UI."""
    rows = category_repository.get_all_categories()
    return [
        {"id": int(row["id"]), "name": str(row["name"]), "type": str(row["type"])}
        for row in rows
    ]


def list_transactions(
    *,
    keyword: str = "",
    category_id: Optional[int] = None,
) -> list[dict]:
    """Ambil transaksi milik user yang sedang login."""
    user = require_login()
    cid = _validate_category(category_id) if category_id is not None else None
    rows = transaction_repository.get_transactions(
        user["id"],
        keyword=(keyword or "").strip(),
        category_id=cid,
    )
    return [_row_to_dict(row) for row in rows]


def get_transaction(transaction_id: int) -> dict:
    """Ambil satu transaksi milik user aktif."""
    user = require_login()
    row = transaction_repository.get_transaction_by_id(int(transaction_id), user["id"])
    if row is None:
        raise TransactionError("Transaksi tidak ditemukan.")
    return _row_to_dict(row)


def create_transaction(
    *,
    category_id: object,
    amount_text: str,
    description: str,
    transaction_date: str,
) -> int:
    """Validasi lalu simpan transaksi baru untuk user aktif."""
    user = require_login()
    cid = _validate_category(category_id)
    amount = _parse_amount(amount_text)
    desc = _normalize_description(description)
    date_value = _validate_date(transaction_date)

    return transaction_repository.create_transaction(
        user_id=user["id"],
        category_id=cid,
        amount=amount,
        description=desc,
        transaction_date=date_value,
    )


def update_transaction(
    transaction_id: int,
    *,
    category_id: object,
    amount_text: str,
    description: str,
    transaction_date: str,
) -> None:
    """Validasi lalu perbarui transaksi milik user aktif."""
    user = require_login()
    cid = _validate_category(category_id)
    amount = _parse_amount(amount_text)
    desc = _normalize_description(description)
    date_value = _validate_date(transaction_date)

    updated = transaction_repository.update_transaction(
        transaction_id=int(transaction_id),
        user_id=user["id"],
        category_id=cid,
        amount=amount,
        description=desc,
        transaction_date=date_value,
    )
    if not updated:
        raise TransactionError("Transaksi tidak ditemukan atau bukan milik Anda.")


def delete_transaction(transaction_id: int) -> None:
    """Hapus transaksi milik user aktif."""
    user = require_login()
    deleted = transaction_repository.delete_transaction(int(transaction_id), user["id"])
    if not deleted:
        raise TransactionError("Transaksi tidak ditemukan atau bukan milik Anda.")




def _row_to_dict(row) -> dict:
    return {
        "id": int(row["id"]),
        "user_id": int(row["user_id"]),
        "category_id": int(row["category_id"]),
        "category_name": str(row["category_name"]),
        "category_type": str(row["category_type"]),
        "amount": int(row["amount"]),
        "description": str(row["description"] or ""),
        "transaction_date": str(row["transaction_date"]),
        "created_at": str(row["created_at"]),
    }
