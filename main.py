import tkinter as tk

# 1. Membuat window
root = tk.Tk()

# 2. Mengatur window
root.title("Aplikasi Pertama")
root.geometry("400x300")

# 3. Membuat komponen
label = tk.Label(root, text="Hello Tkinter!")
label.pack()

# 4. Menjalankan aplikasi
root.mainloop()