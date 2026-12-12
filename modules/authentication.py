"""Modul autentikasi: register, login, logout, dan hashing password.

Tanggung jawab:
- Validasi input kredensial (lapisan bisnis).
- Hashing & verifikasi password dengan PBKDF2-HMAC-SHA256.
- Menyimpan / mengambil user lewat database.user_repository.
- Menyediakan session sederhana (current_user) untuk isolasi data.

Modul ini TIDAK berisi SQL dan TIDAK berisi kode Tkinter.
"""

from __future__ import annotations

import hashlib
import hmac
import os
from typing import Optional

from database import user_repository

# Parameter hashing. Disimpan bersama hash agar mudah dinaikkan di masa depan
# tanpa mematahkan hash lama (format menyimpan iterations).
_HASH_ALGORITHM = "sha256"
_HASH_ITERATIONS = 200_000
_SALT_BYTES = 16

# Session sederhana: menyimpan user yang sedang login.
# None berarti belum ada yang login. Struktur datanya sengaja kecil
# (hanya data yang dibutuhkan UI), bukan seluruh row DB.
_current_user: Optional[dict] = None


class AuthError(ValueError):
    """Kesalahan autentikasi/validasi yang aman ditampilkan ke user."""


def _normalize_username(username: str) -> str:
    """Rapikan username: hilangkan spasi pinggir."""
    return username.strip()


def _validate_username(username: str) -> str:
    username = _normalize_username(username)
    if not username:
        raise AuthError("Username tidak boleh kosong.")
    if len(username) < 3:
        raise AuthError("Username minimal 3 karakter.")
    if len(username) > 30:
        raise AuthError("Username maksimal 30 karakter.")
    if " " in username:
        raise AuthError("Username tidak boleh mengandung spasi.")
    # Batasi karakter agar sederhana dan aman dipakai di UI.
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")
    if any(ch not in allowed for ch in username):
        raise AuthError("Username hanya boleh berisi huruf, angka, dan underscore (_).")
    return username


def _validate_password(password: str) -> str:
    if not password:
        raise AuthError("Password tidak boleh kosong.")
    if len(password) < 6:
        raise AuthError("Password minimal 6 karakter.")
    return password


def hash_password(password: str) -> str:
    """Hash password dengan PBKDF2-HMAC-SHA256 + salt acak.

    Format yang disimpan:
        pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>

    Menyimpan iterations & salt bersama hash membuat verifikasi tetap bisa
    dilakukan meski parameter diubah di versi berikutnya.
    """
    salt = os.urandom(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        _HASH_ALGORITHM,
        password.encode("utf-8"),
        salt,
        _HASH_ITERATIONS,
    )
    return f"pbkdf2_{_HASH_ALGORITHM}${_HASH_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verifikasi password terhadap hash yang tersimpan.

    Mengembalikan False (bukan melempar exception) untuk password salah
    atau format hash yang tidak dikenali, agar caller bisa memberi pesan
    generik "username/password salah".
    """
    try:
        scheme, iterations_str, salt_hex, hash_hex = stored_hash.split("$", 3)
        if scheme != f"pbkdf2_{_HASH_ALGORITHM}":
            return False
        iterations = int(iterations_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, AttributeError):
        # Format hash rusak/tidak dikenal -> anggap tidak valid.
        return False

    candidate = hashlib.pbkdf2_hmac(
        _HASH_ALGORITHM,
        password.encode("utf-8"),
        salt,
        iterations,
    )
    # compare_digest mencegah timing-attack (perbandingan waktu konstan).
    return hmac.compare_digest(candidate, expected)


def register(username: str, password: str, confirm_password: str) -> dict:
    """Daftarkan user baru.

    Args:
        username: nama pengguna.
        password: password plain text (akan di-hash, tidak disimpan mentah).
        confirm_password: konfirmasi password.

    Returns:
        dict user yang baru dibuat (id, username).

    Raises:
        AuthError: jika input tidak valid atau username sudah dipakai.
        RuntimeError: jika operasi database gagal.
    """
    username = _validate_username(username)
    password = _validate_password(password)
    if password != confirm_password:
        raise AuthError("Konfirmasi password tidak cocok.")

    # Cek dulu agar pesan error lebih ramah (selain constraint UNIQUE di DB).
    existing = user_repository.get_user_by_username(username)
    if existing is not None:
        raise AuthError("Username sudah digunakan.")

    password_hash = hash_password(password)
    user_id = user_repository.create_user(username, password_hash)
    return {"id": user_id, "username": username}


def login(username: str, password: str) -> dict:
    """Autentikasi user dan set session aktif.

    Returns:
        dict user yang login (id, username).

    Raises:
        AuthError: jika kredensial salah atau input tidak valid.
        RuntimeError: jika operasi database gagal.
    """
    username = _normalize_username(username)
    if not username or not password:
        raise AuthError("Username dan password wajib diisi.")

    user = user_repository.get_user_by_username(username)
    # Pesan sengaja generik agar tidak membocorkan apakah username ada.
    if user is None or not verify_password(password, user["password_hash"]):
        raise AuthError("Username atau password salah.")

    session_user = {"id": int(user["id"]), "username": str(user["username"])}
    set_current_user(session_user)
    return session_user


def logout() -> None:
    """Hapus session user aktif."""
    global _current_user
    _current_user = None


def get_current_user() -> Optional[dict]:
    """Kembalikan user yang sedang login, atau None."""
    return _current_user


def set_current_user(user: Optional[dict]) -> None:
    """Set session user aktif (dipakai internal modul ini)."""
    global _current_user
    _current_user = user


def require_login() -> dict:
    """Ambil user aktif atau gagalkan jika belum login.

    Berguna sebagai guard di lapisan modul/UI sebelum mengakses data user.

    Raises:
        AuthError: jika belum ada user yang login.
    """
    user = get_current_user()
    if user is None:
        raise AuthError("Silakan login terlebih dahulu.")
    return user
