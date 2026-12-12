import tkinter as tk

# 1. Membuat window utama
root = tk.Tk()
root.title("MoneyTrack Dashboard")
root.geometry("800x500")
root.configure(bg="#F4F6F9")
root.resizable(False, False)


# 2. Membuat Frame Header
header_frame = tk.Frame(root, bg="white", height=60, bd=1, relief="solid")
header_frame.configure(highlightbackground="#E2E8F0", highlightthickness=1, bd=0)

# Atur posisi header_frame
header_frame.pack(fill="x", side="top")
header_frame.pack_propagate(False)

# Tambahkan Label MoneyTrack
title_label = tk.Label(
    header_frame,
    text="MoneyTrack",
    font=("Segoe UI", 16, "bold"),
    bg="white",
    fg="#1E293B"
)
title_label.pack(side="left", padx=25, pady=15)

sub_label = tk.Label(
    header_frame,
    text="Dashboard",
    font=("Segoe UI", 10, "bold"),
    bg="#DCFCE7",
    fg="#15803D",
    padx=10,
    pady=4
)
sub_label.pack(side="right", padx=25, pady=15)


# Container Utama untuk membagi kiri (Summary) dan kanan (History)
content_frame = tk.Frame(root, bg="#F4F6F9")
content_frame.pack(fill="both", expand=True, padx=25, pady=20)


# 3. Membuat Frame Summary
summary_frame = tk.Frame(
    content_frame,
    bg="white",
    width=430,
    highlightbackground="#E2E8F0",
    highlightthickness=1
)

# Atur posisi summary_frame (di sebelah kiri)
summary_frame.pack(side="left", fill="both", expand=True, padx=(0, 15))
summary_frame.pack_propagate(False)

summary_title = tk.Label(
    summary_frame,
    text="Financial Summary",
    font=("Segoe UI", 13, "bold"),
    bg="white",
    fg="#1E293B"
)
summary_title.pack(anchor="w", padx=20, pady=(20, 15))

# Wadah baris atas untuk kartu Income dan Expense
cards_row = tk.Frame(summary_frame, bg="white")
cards_row.pack(fill="x", padx=20, pady=(0, 15))

# Tambahkan Label Income (dalam kartu kiri)
income_card = tk.Frame(cards_row, bg="#F8FAFC", padx=15, pady=15, highlightbackground="#E2E8F0", highlightthickness=1)
income_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

tk.Label(income_card, text="Total Income", font=("Segoe UI", 10, "bold"), bg="#F8FAFC", fg="#64748B").pack(anchor="w")
income_label = tk.Label(income_card, text="$ 6,230", font=("Segoe UI", 18, "bold"), bg="#F8FAFC", fg="#15803D")
income_label.pack(anchor="w", pady=(5, 0))

# Tambahkan Label Expense (dalam kartu kanan)
expense_card = tk.Frame(cards_row, bg="#F8FAFC", padx=15, pady=15, highlightbackground="#E2E8F0", highlightthickness=1)
expense_card.pack(side="left", fill="both", expand=True, padx=(8, 0))

tk.Label(expense_card, text="Total Expense", font=("Segoe UI", 10, "bold"), bg="#F8FAFC", fg="#64748B").pack(anchor="w")
expense_label = tk.Label(expense_card, text="$ 2,740", font=("Segoe UI", 18, "bold"), bg="#F8FAFC", fg="#DC2626")
expense_label.pack(anchor="w", pady=(5, 0))

# Tambahkan Label Balance (dalam kartu bawah lebar penuh)
balance_card = tk.Frame(summary_frame, bg="#F8FAFC", padx=15, pady=18, highlightbackground="#E2E8F0", highlightthickness=1)
balance_card.pack(fill="x", padx=20)

tk.Label(balance_card, text="Total Balance", font=("Segoe UI", 11, "bold"), bg="#F8FAFC", fg="#64748B").pack(anchor="w")
balance_label = tk.Label(balance_card, text="$ 3,490", font=("Segoe UI", 22, "bold"), bg="#F8FAFC", fg="#1D63DC")
balance_label.pack(anchor="w", pady=(5, 0))


# 4. Membuat Frame Transaction History
history_frame = tk.Frame(
    content_frame,
    bg="white",
    width=300,
    highlightbackground="#E2E8F0",
    highlightthickness=1
)

# Atur posisi history_frame (di sebelah kanan)
history_frame.pack(side="right", fill="both")
history_frame.pack_propagate(False)

# Tambahkan Label Transaction History
history_title = tk.Label(
    history_frame,
    text="Transaction History",
    font=("Segoe UI", 13, "bold"),
    bg="white",
    fg="#1E293B"
)
history_title.pack(anchor="w", padx=20, pady=(20, 12))

# Contoh daftar item transaksi sesuai gambar
sample_transactions = [
    ("Car Expense", "-$920", "#DC2626"),
    ("Utility", "-$320", "#DC2626"),
    ("Rent Income", "+$1,850", "#15803D"),
    ("Flight ticket", "-$1,200", "#DC2626"),
    ("Dividend", "+$180", "#15803D"),
    ("Grocery buying", "-$300", "#DC2626"),
]

for name, amount, color in sample_transactions:
    item_row = tk.Frame(history_frame, bg="#F8FAFC", padx=12, pady=8)
    item_row.pack(fill="x", padx=20, pady=4)
    
    tk.Label(item_row, text=name, font=("Segoe UI", 9, "bold"), bg="#F8FAFC", fg="#334155").pack(side="left")
    tk.Label(item_row, text=amount, font=("Segoe UI", 9, "bold"), bg="#F8FAFC", fg=color).pack(side="right")


# 5. Menjalankan aplikasi
root.mainloop()
