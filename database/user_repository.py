"""Operasi data (CRUD) untuk tabel users.

Modul ini adalah satu-satunya tempat yang menjalankan SQL terkait user.
Lapisan modules/authentication.py memanggil fungsi-fungsi ini,
bukan menulis SQL sendiri — supaya batas Data Access Layer tetap jelas.
"""

from __future__ import annotations

import sqlite3
from typing import Optional

from database.connection import get_connection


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
            cursor = conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?);",
                (username, password_hash),
            )
            return int(cursor.lastrowid)
    except sqlite3.IntegrityError as e:
        # UNIQUE constraint pada username akan memicu IntegrityError.
        raise ValueError("Username sudah digunakan.") from e
    except (sqlite3.Error, RuntimeError) as e:
        raise RuntimeError(f"Gagal menyimpan user baru: {e}") from e


def get_user_by_username(username: str) -> Optional[sqlite3.Row]:
    """Ambil satu user berdasarkan username.

    Returns:
        sqlite3.Row jika ditemukan, None jika tidak ada.
    """
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, username, password_hash, created_at FROM users WHERE username = ?;",
                (username,),
            )
            return cursor.fetchone()
    except (sqlite3.Error, RuntimeError) as e:
        raise RuntimeError(f"Gagal mengambil data user: {e}") from e


def get_user_by_id(user_id: int) -> Optional[sqlite3.Row]:
    """Ambil satu user berdasarkan ID.

    Returns:
        sqlite3.Row jika ditemukan, None jika tidak ada.
    """
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, username, password_hash, created_at FROM users WHERE id = ?;",
                (user_id,),
            )
            return cursor.fetchone()
    except (sqlite3.Error, RuntimeError) as e:
        raise RuntimeError(f"Gagal mengambil data user: {e}") from e
