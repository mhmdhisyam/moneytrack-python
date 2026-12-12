"""Utilitas kecil yang dipakai lintas modul/UI.

Sengaja dipisah agar fungsi umum (seperti format Rupiah) tidak membuat
ketergantungan aneh antar-layer (mis. UI dashboard mengimpor modul transaksi
hanya untuk formatting).
"""

from __future__ import annotations


def format_rupiah(amount: int) -> str:
    """Format integer Rupiah menjadi string yang mudah dibaca.

    Contoh:
        15000 -> "Rp 15.000"
    """
    value = int(amount)
    sign = "-" if value < 0 else ""
    abs_value = abs(value)
    formatted = f"{abs_value:,}".replace(",", ".")
    return f"{sign}Rp {formatted}"
