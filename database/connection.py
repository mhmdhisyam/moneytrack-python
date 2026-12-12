"""Koneksi database terpusat untuk MoneyTrack.

Mendukung dua backend:

- ``access`` : Microsoft Access (``.accdb``) melalui pyodbc + driver ACE.
  Ini backend default saat aplikasi dijalankan di Windows.
- ``sqlite`` : SQLite lokal (``.db``). Backend default di Linux/macOS dan
  dipakai untuk pengembangan.

Backend dipilih lewat environment variable ``DB_BACKEND=access|sqlite``.
Lokasi file database bisa dioverride lewat ``MONEYTRACK_DB``.

Modul ini juga menyediakan wrapper kecil (``Connection``, ``Cursor``, ``Row``)
supaya kode repository tidak perlu tahu driver mana yang sedang dipakai:
``with get_connection() as conn``, ``conn.execute(...)``, ``conn.insert(...)``,
dan akses baris lewat nama kolom (``row["username"]``) tetap sama.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any, Iterator, Mapping, Optional, Sequence

# Path proyek; dipakai untuk menentukan lokasi file DB default.
BASE_DIR = Path(__file__).resolve().parent.parent

_BACKEND_ENV = os.environ.get(
    "DB_BACKEND", "access" if os.name == "nt" else "sqlite"
).strip().lower()

if _BACKEND_ENV not in ("access", "sqlite"):
    raise RuntimeError(
        f"Nilai DB_BACKEND tidak dikenal: {_BACKEND_ENV!r}. "
        "Gunakan 'access' atau 'sqlite'."
    )

#: Backend aktif: "access" atau "sqlite".
BACKEND: str = _BACKEND_ENV

_DEFAULT_DB_NAME = "moneytrack.accdb" if BACKEND == "access" else "moneytrack.db"
_DB_OVERRIDE = os.environ.get("MONEYTRACK_DB", "").strip()

#: Lokasi file database yang dipakai aplikasi.
DB_PATH: Path = (
    Path(_DB_OVERRIDE).expanduser().resolve()
    if _DB_OVERRIDE
    else BASE_DIR / _DEFAULT_DB_NAME
)

#: Nama driver ODBC Access. Bisa diganti lewat env ACCESS_DRIVER.
ACCESS_DRIVER: str = os.environ.get(
    "ACCESS_DRIVER", "Microsoft Access Driver (*.mdb, *.accdb)"
).strip()

if BACKEND == "access":
    try:
        import pyodbc
    except ImportError as exc:  # pragma: no cover - tergantung platform
        raise RuntimeError(
            "Backend 'access' membutuhkan paket pyodbc. "
            "Jalankan: pip install pyodbc"
        ) from exc

    # Connection pooling mematikan sangat penting: @@IDENTITY harus dibaca
    # dari koneksi yang sama dengan INSERT, bukan koneksi lain dari pool.
    pyodbc.pooling = False

    DB_ERRORS: tuple[type[Exception], ...] = (pyodbc.Error,)
    INTEGRITY_ERRORS: tuple[type[Exception], ...] = (pyodbc.IntegrityError,)
else:
    DB_ERRORS = (sqlite3.Error,)
    INTEGRITY_ERRORS = (sqlite3.IntegrityError,)

#: Gabungan error database + RuntimeError, siap dipakai di ``except``.
CONNECTION_ERRORS: tuple[type[Exception], ...] = DB_ERRORS + (RuntimeError,)


def is_access() -> bool:
    """True jika backend yang aktif adalah Microsoft Access."""
    return BACKEND == "access"


class Row(Mapping[str, Any]):
    """Satu baris hasil query yang bisa diakses lewat nama kolom.

    Meniru perilaku ``sqlite3.Row`` supaya lapisan di atasnya tidak perlu
    berubah saat backend berganti: ``row["username"]`` maupun ``row[0]``.
    """

    __slots__ = ("_keys", "_values", "_index")

    def __init__(self, keys: Sequence[str], values: Sequence[Any]) -> None:
        self._keys: tuple[str, ...] = tuple(keys)
        self._values: tuple[Any, ...] = tuple(values)
        self._index: dict[str, int] = {name: i for i, name in enumerate(self._keys)}

    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, (int, slice)):
            return self._values[key]
        try:
            return self._values[self._index[key]]
        except KeyError as exc:
            raise KeyError(f"Kolom tidak ditemukan: {key!r}") from exc

    def __iter__(self) -> Iterator[str]:
        return iter(self._keys)

    def __len__(self) -> int:
        return len(self._keys)

    def __repr__(self) -> str:
        isi = ", ".join(f"{k!r}: {v!r}" for k, v in self.items())
        return f"Row({{{isi}}})"


class Cursor:
    """Wrapper cursor yang selalu mengembalikan :class:`Row`."""

    __slots__ = ("_raw", "_backend", "_keys")

    def __init__(self, raw: Any, backend: str) -> None:
        self._raw = raw
        self._backend = backend
        self._keys: list[str] = []

    def _refresh_keys(self) -> None:
        description = getattr(self._raw, "description", None)
        self._keys = [str(col[0]) for col in description] if description else []

    def execute(self, sql: str, params: Sequence[Any] = ()) -> "Cursor":
        self._raw.execute(sql, tuple(params))
        self._refresh_keys()
        return self

    def executemany(
        self, sql: str, seq_of_params: Sequence[Sequence[Any]]
    ) -> "Cursor":
        self._raw.executemany(sql, [tuple(p) for p in seq_of_params])
        self._refresh_keys()
        return self

    def fetchone(self) -> Optional[Row]:
        row = self._raw.fetchone()
        return None if row is None else Row(self._keys, tuple(row))

    def fetchall(self) -> list[Row]:
        return [Row(self._keys, tuple(row)) for row in self._raw.fetchall()]

    def __iter__(self) -> Iterator[Row]:
        for row in self._raw:
            yield Row(self._keys, tuple(row))

    def table_exists(self, name: str) -> bool:
        """Cek apakah sebuah tabel sudah ada (dipakai saat inisialisasi)."""
        if self._backend == "sqlite":
            cur = self.execute(
                "SELECT COUNT(*) AS count FROM sqlite_master "
                "WHERE type = 'table' AND name = ?;",
                (name,),
            )
            row = cur.fetchone()
            return bool(row and int(row["count"]) > 0)

        # Access: pakai metadata ODBC (SQLTables), lebih aman daripada
        # membaca MSysObjects yang bisa saja tidak bisa diakses.
        # Catatan: ``pyodbc`` memakai cursor yang sama, jangan ditutup di sini
        # karena cursor ini masih dipakai untuk query berikutnya.
        tables = self._raw.tables(table=name, tableType="TABLE")
        return tables.fetchone() is not None

    @property
    def rowcount(self) -> int:
        return int(self._raw.rowcount)

    @property
    def lastrowid(self) -> int:
        return int(getattr(self._raw, "lastrowid", 0) or 0)

    def close(self) -> None:
        self._raw.close()


class Connection:
    """Wrapper koneksi agar API-nya seragam untuk SQLite dan Access."""

    __slots__ = ("_raw", "_backend")

    def __init__(self, raw: Any, backend: str) -> None:
        self._raw = raw
        self._backend = backend

    def __enter__(self) -> "Connection":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        try:
            if exc_type is None:
                self._raw.commit()
            else:
                # Jangan sampai kegagalan rollback menutupi error aslinya.
                try:
                    self._raw.rollback()
                except Exception:  # pragma: no cover - defensif
                    pass
        finally:
            # Selalu tutup koneksi: Access meninggalkan file lock (.laccdb)
            # jika koneksi dibiarkan terbuka.
            self._raw.close()
        return False

    def cursor(self) -> Cursor:
        return Cursor(self._raw.cursor(), self._backend)

    def execute(self, sql: str, params: Sequence[Any] = ()) -> Cursor:
        return self.cursor().execute(sql, params)

    def executemany(
        self, sql: str, seq_of_params: Sequence[Sequence[Any]]
    ) -> Cursor:
        return self.cursor().executemany(sql, seq_of_params)

    def insert(self, sql: str, params: Sequence[Any] = ()) -> int:
        """Jalankan INSERT lalu kembalikan ID baris baru.

        SQLite memakai ``cursor.lastrowid``; Access memakai ``@@IDENTITY``
        dari koneksi yang sama.
        """
        cursor = self._raw.cursor()
        try:
            cursor.execute(sql, tuple(params))
            if self._backend == "sqlite":
                return int(cursor.lastrowid or 0)

            # Access: baca identity dari cursor/koneksi yang sama.
            cursor.execute("SELECT @@IDENTITY;")
            row = cursor.fetchone()
            return int(row[0]) if row is not None else 0
        finally:
            cursor.close()

    def commit(self) -> None:
        self._raw.commit()

    def rollback(self) -> None:
        self._raw.rollback()

    def close(self) -> None:
        self._raw.close()


def _ensure_access_db() -> None:
    """Buat file ``.accdb`` kosong jika belum ada.

    Driver ODBC Access tidak bisa membuat database baru (Access tidak
    mendukung ``CREATE DATABASE``). Paket ``msaccessdb`` membuat file kosong
    tanpa perlu Microsoft Access terpasang, lalu tabel dibuat oleh
    :func:`database.schema.init_db`.
    """
    if DB_PATH.exists():
        return

    try:
        import msaccessdb
    except ImportError as exc:
        raise RuntimeError(
            "File database Access belum ada dan paket 'msaccessdb' belum "
            "terpasang. Jalankan: pip install msaccessdb"
        ) from exc

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        msaccessdb.create(str(DB_PATH))
    except Exception as exc:  # pragma: no cover - bergantung environment
        raise RuntimeError(
            f"Gagal membuat file database Access baru ({DB_PATH}): {exc}"
        ) from exc


def get_connection(*, autocommit: bool = False) -> Connection:
    """Buat dan kembalikan koneksi database sesuai backend aktif.

    Args:
        autocommit: True untuk operasi DDL (CREATE TABLE) di Access.

    Raises:
        RuntimeError: jika koneksi gagal dibuka.
    """
    if BACKEND == "sqlite":
        try:
            DB_PATH.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(
                str(DB_PATH),
                isolation_level=None if autocommit else "",
            )
            # Wajib di SQLite: foreign key default-nya OFF per koneksi.
            conn.execute("PRAGMA foreign_keys = ON;")
        except sqlite3.Error as exc:
            raise RuntimeError(
                f"Gagal membuka koneksi SQLite ({DB_PATH}): {exc}"
            ) from exc
        return Connection(conn, "sqlite")

    # --- Microsoft Access -------------------------------------------------
    # Pastikan file .accdb sudah ada sebelum membuka koneksi.
    _ensure_access_db()
    conn_str = f"DRIVER={{{ACCESS_DRIVER}}};DBQ={DB_PATH};"

    try:
        conn = pyodbc.connect(conn_str, autocommit=autocommit)
    except pyodbc.Error as exc:  # pragma: no cover - Windows only
        raise RuntimeError(
            f"Gagal membuka database Access ({DB_PATH}).\n"
            "Pastikan 'Microsoft Access Database Engine' sudah terpasang "
            f"dan bitness-nya sama dengan Python. Detail: {exc}"
        ) from exc

    return Connection(conn, "access")
