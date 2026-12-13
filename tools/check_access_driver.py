"""Cek kesiapan backend Microsoft Access di komputer ini.

Jalankan sebelum memakai aplikasi di Windows:

    python tools/check_access_driver.py

Skrip ini hanya membaca informasi sistem, tidak mengubah apa pun.
"""

from __future__ import annotations

import os
import struct
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def main() -> int:
    bitness = struct.calcsize("P") * 8
    print(f"Python            : {sys.version.split()[0]} ({bitness}-bit)")
    print(f"Platform          : {sys.platform} / {os.name}")

    if os.name != "nt":
        print("\nCatatan: Microsoft Access hanya bisa dipakai di Windows.")
        print("Di Linux/macOS gunakan backend sqlite: DB_BACKEND=sqlite")
        return 1

    try:
        import pyodbc
    except ImportError:
        print("\n[GAGAL] pyodbc belum terpasang. Jalankan: pip install -r requirements.txt")
        return 1

    print(f"pyodbc            : {pyodbc.version}")

    drivers = [d for d in pyodbc.drivers() if "Access" in d]
    print(f"Driver Access     : {drivers if drivers else 'TIDAK ADA'}")

    if not drivers:
        print("\n[GAGAL] Install 'Microsoft Access Database Engine' dengan bitness")
        print(f"sama seperti Python ({bitness}-bit), lalu jalankan ulang skrip ini.")
        return 1

    db_path = Path(os.environ.get("MONEYTRACK_DB", BASE_DIR / "moneytrack.accdb"))
    print(f"Target database   : {db_path}")

    try:
        conn = pyodbc.connect(
            f"DRIVER={{{drivers[0]}}};DBQ={db_path};", autocommit=True
        )
        conn.close()
        print("\n[OK] Koneksi ke Microsoft Access berhasil.")
        return 0
    except pyodbc.Error as exc:
        print(f"\n[GAGAL] Tidak bisa membuka database: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
