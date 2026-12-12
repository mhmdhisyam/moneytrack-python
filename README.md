# MoneyTrack

**Aplikasi Desktop Manajemen Keuangan Pribadi (Python + Tkinter + SQLite)**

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
- SQLite lokal (`moneytrack.db`) dengan `PRAGMA foreign_keys = ON`
- Semua query SQL menggunakan **parameterized queries** (`?`)
- Validasi input dan penanganan error (`try-except`) agar aplikasi tidak mudah crash
- Mata uang Rupiah disimpan sebagai `INTEGER` (tanpa desimal)

## Tech Stack

- **Python 3**
- **Tkinter / ttk** (GUI desktop)
- **SQLite3** (database lokal)
- **hashlib / hmac / secrets (`os.urandom`)** untuk hashing password PBKDF2-HMAC

## Struktur Proyek

```text
moneytrack-python/
├── main.py                      # Entry point aplikasi + navigasi antar layar
├── moneytrack.db                # Database SQLite lokal (dibuat otomatis saat runtime)
├── database/                    # Data Access Layer (SQL/SQLite)
│   ├── __init__.py
│   ├── connection.py            # Koneksi DB + konfigurasi PRAGMA foreign_keys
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
└── ui/                          # Presentation Layer (Tkinter/ttk)
    ├── __init__.py
    ├── styles.py                # Tema/style UI (warna, font, komponen ttk)
    ├── login.py                 # Layar login
    ├── register.py              # Layar register
    ├── dashboard.py             # Layar dashboard ringkasan
    └── transactions.py          # Layar CRUD transaksi + search/filter
```

## Desain Database

Aplikasi menggunakan database SQLite lokal bernama `moneytrack.db`.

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

### 1. Masuk ke folder project
```bash
cd /home/oxyzm/project/Money_Tracker/moneytrack-python
```

### 2. Jalankan aplikasi
```bash
python3 main.py
```

Atau (tergantung sistem):

```bash
python main.py
```

Saat pertama kali dijalankan, aplikasi akan otomatis:
- membuat file `moneytrack.db` (jika belum ada)
- membuat tabel yang dibutuhkan
- mengisi kategori default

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

## Catatan Pengembangan

- Proyek ini dikerjakan secara bertahap (setup database, auth, CRUD transaksi, dashboard, lalu polish UI).
- Fokus utama proyek: pembelajaran Python desktop app, pemisahan layer, dan praktik dasar keamanan (hashing password + parameterized query).
- Database `moneytrack.db` adalah file lokal; jangan di-commit jika berisi data pribadi.

## Author

Dikembangkan sebagai proyek pembelajaran pribadi.
