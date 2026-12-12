# MoneyTrack

**Personal Finance Management Application**

MoneyTrack is a simple desktop application designed to help students manage their personal finances.

## About

MoneyTrack helps students track their income, expenses, and financial activities through a simple graphical user interface.

This project is built as a learning project using Python.

## Features

- [x] User Registration and Login
- [x] Financial Dashboard
- [x] Add Income
- [x] Add Expenses
- [x] Transaction History
- [x] Update Transactions
- [x] Delete Transactions
- [x] Financial Summary
- [x] Search & filter transactions by category
- [x] Per-user data isolation (each user sees only their own transactions)

## Tech Stack

- Python 3
- Tkinter (GUI)
- SQLite3 (local database: `moneytrack.db`)
- PBKDF2-HMAC-SHA256 password hashing

## Project Structure

```text
moneytrack-python/
├── main.py                  # App entry point (Tkinter navigation)
├── database/                # Data Access Layer (SQLite only)
│   ├── connection.py        # DB connection + PRAGMA foreign_keys=ON
│   ├── schema.py            # table creation + default category seeding
│   ├── user_repository.py
│   ├── category_repository.py
│   ├── transaction_repository.py
│   └── finance_repository.py
├── modules/                 # Business Logic Layer
│   ├── authentication.py    # register/login/logout + PBKDF2 hashing
│   ├── transaction.py       # validation + transaction use-cases
│   ├── finance.py           # dashboard summary calculation
│   └── utils.py             # shared helpers (Rupiah formatting)
└── ui/                      # Presentation Layer (Tkinter)
    ├── login.py
    ├── register.py
    ├── dashboard.py
    └── transactions.py
```

## How to Run

1. Make sure Python 3 is installed (Tkinter is included in standard Python installs on most systems).
2. Run the app:

```bash
python main.py
```

On first run, MoneyTrack will create `moneytrack.db` automatically and seed default categories.

## Notes

- Currency is stored as integer Rupiah (no decimals).
- Passwords are never stored as plain text.
- All transaction queries are scoped by logged-in `user_id` to prevent cross-user access.

## Project Status

MVP implemented (Phase 1-5). Ready for manual end-to-end testing and portfolio/demo use.

## Author

Developed as a personal learning project.
