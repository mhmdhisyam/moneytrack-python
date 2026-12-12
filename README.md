# MoneyTrack

**Aplikasi Desktop Manajemen Keuangan Pribadi (Python + Tkinter + Microsoft Access)**

MoneyTrack adalah aplikasi desktop sederhana untuk membantu mahasiswa mencatat pemasukan/pengeluaran, melihat ringkasan keuangan, dan mengelola transaksi secara personal. Proyek ini dibuat bertahap sebagai proyek pembelajaran dengan fokus pada struktur kode yang rapi, modular, dan aman untuk level pemula-menengah.

## Fitur yang Sudah Dikerjakan

### 1. Autentikasi & Keamanan Dasar
- Register akun baru
- Login dan logout
- Session user sederhana (user yang sedang login)
- Isolasi data per user (setiap user hanya melihat transaksi miliknya sendiri)
- Password **tidak disimpan plain text**, tetapi di-hash menggunakan **PBKDF2-HMAC-SHA256** (dengan salt)

### 2. Dashboard Keuangan
- Menampilkan total pemasukan (Income)
- Menampilkan total pengeluaran (Expense)
- Menampilkan saldo (`Total Income - Total Expense`)
- Menampilkan jumlah transaksi
- Tombol refresh ringkasan

### 3. Manajemen Transaksi (CRUD)
- Tambah transaksi
- Lihat daftar transaksi (menggunakan `Listbox`)
- Edit/update transaksi
- Hapus transaksi (dengan konfirmasi)
- Cari transaksi (keyword)
- Filter transaksi berdasarkan kategori

### 4. Kualitas Kode / Teknis
- Arsitektur dipisah per layer: `ui/`, `modules/`, `database/`
- Database Microsoft Access (`moneytrack.accdb`) lewat `pyodbc` + driver ACE
- File `.accdb` dibuat otomatis saat pertama kali dijalankan menggunakan `msaccessdb`
- SQLite (`moneytrack.db`) tetap tersedia sebagai backend pengembangan di Linux/macOS
- Semua query SQL menggunakan **parameterized queries** (`?`)
- Validasi input dan penanganan error (`try-except`) agar aplikasi tidak mudah crash
- Mata uang Rupiah disimpan sebagai `INTEGER` (tanpa desimal)

## Tech Stack

- **Python 3**
- **Tkinter / ttk** (GUI desktop)
- **Microsoft Access** (`pyodbc` + Microsoft Access Database Engine) — backend utama
- **msaccessdb** — membuat file `.accdb` kosong secara otomatis (driver ODBC Access tidak bisa membuat database baru)
- **SQLite3** — backend alternatif untuk pengembangan di Linux/macOS
- **hashlib / hmac / secrets (`os.urandom`)** untuk hashing password PBKDF2-HMAC

## Struktur Proyek

```text
moneytrack-python/
├── main.py                      # Entry point aplikasi + navigasi antar layar
├── requirements.txt             # Dependensi Python (pyodbc)
├── moneytrack.accdb             # Database Microsoft Access (dibuat saat runtime)
├── moneytrack.db                # Database SQLite (khusus backend sqlite)
├── database/                    # Data Access Layer
│   ├── __init__.py
│   ├── connection.py            # Koneksi Access/SQLite + wrapper Row/Cursor
│   ├── schema.py                # Pembuatan tabel + seeding kategori default
│   ├── user_repository.py       # Query user (create/get)
│   ├── category_repository.py   # Query kategori
│   ├── transaction_repository.py# CRUD transaksi (selalu filter user_id)
│   └── finance_repository.py    # Query agregasi ringkasan dashboard
├── modules/                     # Business Logic Layer
│   ├── __init__.py
│   ├── authentication.py        # Validasi auth, hashing PBKDF2, session login
│   ├── transaction.py           # Validasi & use-case transaksi
│   ├── finance.py               # Perhitungan ringkasan dashboard
│   └── utils.py                 # Helper bersama (format Rupiah)
├── tools/
│   ├── check_access_driver.py       # Cek driver Access di Windows
│   └── migrate_sqlite_to_access.py  # Salin data SQLite -> Access
└── ui/                          # Presentation Layer (Tkinter/ttk)
    ├── __init__.py
    ├── styles.py                # Tema/style UI (warna, font, komponen ttk)
    ├── login.py                 # Layar login
    ├── register.py              # Layar register
    ├── dashboard.py             # Layar dashboard ringkasan
    └── transactions.py          # Layar CRUD transaksi + search/filter
```

## Desain Database

Backend dipilih lewat environment variable `DB_BACKEND`:

| Nilai | Backend | Default di |
|---|---|---|
| `access` | Microsoft Access (`moneytrack.accdb`) | Windows |
| `sqlite` | SQLite (`moneytrack.db`) | Linux/macOS |

Lokasi file database bisa diganti dengan `MONEYTRACK_DB=/path/ke/file`. Contoh:

```bash
# Windows (PowerShell)
$env:DB_BACKEND="access"; python main.py

# Linux (pengembangan)
DB_BACKEND=sqlite python3 main.py
```

### Perbedaan tipe data per backend
| Konsep | SQLite | Access |
|---|---|---|
| Primary key auto | `INTEGER PRIMARY KEY AUTOINCREMENT` | `COUNTER PRIMARY KEY` |
| Teks | `TEXT` | `TEXT(n)` |
| Timestamp | `TEXT` + default `datetime('now')` | `TEXT(19)`, diisi dari Python |
| `CHECK` / `ON DELETE` | didukung | tidak didukung via DDL ODBC |

### Tabel `users`
- `id` (PK)
- `username` (UNIQUE)
- `password_hash`
- `created_at`

### Tabel `categories`
- `id` (PK)
- `name`
- `type` (`Income` / `Expense`)

### Tabel `transactions`
- `id` (PK)
- `user_id` (FK -> `users.id`)
- `category_id` (FK -> `categories.id`)
- `amount` (`INTEGER`, Rupiah)
- `description`
- `transaction_date`
- `created_at`

### Kategori Default (Seeding)
Saat aplikasi pertama dijalankan, kategori berikut otomatis dibuat:
- Makanan (Expense)
- Transportasi (Expense)
- Pendidikan (Expense)
- Hiburan (Expense)
- Kesehatan (Expense)
- Gaji/Uang Saku (Income)
- Lainnya (Expense)
- Lainnya (Income)

## Cara Menjalankan Project

### A. Di Windows (menggunakan Microsoft Access)

1. Install **Microsoft Access Database Engine 2016 Redistributable** yang bitness-nya
   sama dengan Python kamu (x64 untuk Python 64-bit).
2. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Masuk ke folder project lalu jalankan:
   ```bash
   python main.py
   ```

Saat pertama kali dijalankan, aplikasi akan otomatis:
- membuat file `moneytrack.accdb` (jika belum ada) menggunakan paket `msaccessdb`
  — driver ODBC Access sendiri tidak bisa membuat file database baru
- membuat tabel yang dibutuhkan
- mengisi kategori default

> Catatan: `msaccessdb` sudah termasuk di `requirements.txt`, jadi cukup
> `pip install -r requirements.txt`.

### B. Di Linux/macOS (pengembangan, memakai SQLite)

```bash
cd moneytrack-python
DB_BACKEND=sqlite python3 main.py
```

Atau cukup `python3 main.py` (di Linux default-nya memang `sqlite`).

### C. Migrasi data lama dari SQLite ke Access

Jalankan di Windows (setelah driver Access terpasang):

```bash
python tools/migrate_sqlite_to_access.py
```

Skrip ini menyalin seluruh isi `moneytrack.db` ke `moneytrack.accdb` dengan ID
yang sama, lalu menampilkan perbandingan jumlah baris.

## Troubleshooting

### Error: `No module named '_tkinter'` / `libtk8.6.so` not found
Ini berarti library Tk di sistem belum terpasang.

**Arch Linux / Omarchy**
```bash
sudo pacman -S tk
```

**Ubuntu / Debian**
```bash
sudo apt install python3-tk
```

**Fedora**
```bash
sudo dnf install python3-tkinter
```

Setelah install, jalankan lagi:
```bash
python3 main.py
```

### Error: driver Access tidak ditemukan
Pesan seperti `Data source name not found` / `Driver not found` berarti
**Microsoft Access Database Engine** belum terpasang, atau bitness-nya tidak
sama dengan Python. Cek dengan:

```bash
python -c "import struct; print(struct.calcsize('P') * 8, 'bit')"
```

Kalau hasilnya `64 bit`, install Access Database Engine **x64**. Jika `32 bit`,
install yang **x86**.

Untuk memeriksa semuanya sekaligus, jalankan:

```bash
python tools/check_access_driver.py
```

### Error: `No module named 'msaccessdb'`
Paket `msaccessdb` dibutuhkan untuk membuat file `moneytrack.accdb` pertama kali.
Jalankan:

```bash
pip install -r requirements.txt
```

### Error: `Unable to open database file` / `.accdb` tidak bisa dibuat
Pastikan folder project punya izin tulis, dan file `.accdb` tidak sedang dibuka
di aplikasi Microsoft Access lain (file lock `.laccdb`).

### Error: `pip install pyodbc` gagal (build error)
Biasanya karena versi Python terlalu baru dan belum ada wheel siap pakai.
Gunakan Python **3.12/3.13 64-bit** di Windows, lalu install ulang:

```bash
pip install -r requirements.txt
```

## Catatan Pengembangan

- Proyek ini dikerjakan secara bertahap (setup database, auth, CRUD transaksi, dashboard, lalu polish UI).
- Fokus utama proyek: pembelajaran Python desktop app, pemisahan layer, dan praktik dasar keamanan (hashing password + parameterized query).
- Database Access (`.accdb`) dan SQLite (`.db`) adalah file lokal; jangan di-commit jika berisi data pribadi.
- Backend Access tidak mendukung `CHECK` dan `ON DELETE` lewat DDL ODBC, sehingga validasi tetap dilakukan di layer `modules/` (nominal, kategori, dan pemilik data).

## Author

Dikembangkan sebagai proyek pembelajaran pribadi.
