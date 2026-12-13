"""Operasi data (CRUD) untuk tabel users.

Modul ini adalah satu-satunya tempat yang menjalankan SQL terkait user.
Lapisan modules/authentication.py memanggil fungsi-fungsi ini,
bukan menulis SQL sendiri — supaya batas Data Access Layer tetap jelas.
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


def _now() -> str:
    """Timestamp lokal dengan format yang sama di SQLite maupun Access."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_user(username: str, password_hash: str) -> int:
    """Simpan user baru dan kembalikan ID-nya.

    Args:
        username: nama pengguna (sudah divalidasi & dinormalisasi).
        password_hash: hash password (bukan password asli).

    Returns:
        ID user yang baru dibuat.

    Raises:
        ValueError: jika username sudah dipakai.
        RuntimeError: jika operasi database gagal.
    """
    try:
        with get_connection() as conn:
            return conn.insert(
                "INSERT INTO users (username, password_hash, created_at) "
                "VALUES (?, ?, ?);",
                (username, password_hash, _now()),
            )
    except INTEGRITY_ERRORS as exc:
        # UNIQUE constraint pada username akan memicu integrity error.
        raise ValueError("Username sudah digunakan.") from exc
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal menyimpan user baru: {exc}") from exc


def get_user_by_username(username: str) -> Optional[Row]:
    """Ambil satu user berdasarkan username.

    Returns:
        Row jika ditemukan, None jika tidak ada.
    """
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, username, password_hash, created_at "
                "FROM users WHERE username = ?;",
                (username,),
            )
            return cursor.fetchone()
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil data user: {exc}") from exc


def get_user_by_id(user_id: int) -> Optional[Row]:
    """Ambil satu user berdasarkan ID.

    Returns:
        Row jika ditemukan, None jika tidak ada.
    """
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, username, password_hash, created_at "
                "FROM users WHERE id = ?;",
                (user_id,),
            )
            return cursor.fetchone()
    except CONNECTION_ERRORS as exc:
        raise RuntimeError(f"Gagal mengambil data user: {exc}") from exc
