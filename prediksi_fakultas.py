import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# --- 1. Fungsi Setup Database ---
def setup_database():
    """Membuat koneksi ke database dan membuat tabel nilai_siswa."""
    try:
        conn = sqlite3.connect('prediksi.db')
        cursor = conn.cursor()
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS nilai_siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_siswa TEXT NOT NULL,
            biologi INTEGER,
            fisika INTEGER,
            inggris INTEGER,
            prediksi_fakultas TEXT
        )
        ''')
        
        conn.commit()
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Gagal membuat database: {e}")
    finally:
        if conn:
            conn.close()

# --- 2. Fungsi Logika dan Submit Data ---
def submit_data():
    """Mengambil data dari entry, menghitung prediksi, dan menyimpan ke SQLite."""
    
    nama = entry_nama.get()
    
    try:
        bio = int(entry_bio.get())
        fis = int(entry_fis.get())
        ing = int(entry_ing.get())
    except ValueError:
        messagebox.showerror("Input Error", "Nilai Biologi, Fisika, dan Inggris harus berupa angka.")
        return

    if not nama:
        messagebox.showerror("Input Error", "Nama siswa tidak boleh kosong.")
        return
        
    if not (0 <= bio <= 100 and 0 <= fis <= 100 and 0 <= ing <= 100):
        messagebox.showerror("Input Error", "Nilai harus dalam rentang 0-100.")
        return

    prediksi = "Konsultasi Lanjutan (Nilai Sama)" # Default jika nilai tertinggi sama

    # Logika Prediksi
    if bio > fis and bio > ing:
        prediksi = "Kedokteran"
    elif fis > bio and fis > ing:
        prediksi = "Teknik"
    elif ing > bio and ing > fis:
        prediksi = "Bahasa"
    
    try:
        conn = sqlite3.connect('prediksi.db')
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO nilai_siswa (nama_siswa, biologi, fisika, inggris, prediksi_fakultas) VALUES (?, ?, ?, ?, ?)",
            (nama, bio, fis, ing, prediksi)
        )
        
        conn.commit()
        
        messagebox.showinfo("Sukses", 
                            f"Data {nama} berhasil disimpan!\n\n"
                            f"Hasil Prediksi: {prediksi}")
        
        clear_entries()
        refresh_data_table() # Panggil fungsi ini untuk memperbarui tabel
        
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Gagal menyimpan data: {e}")
    finally:
        if conn:
            conn.close()

def clear_entries():
    """Membersihkan semua kotak input."""
    entry_nama.delete(0, tk.END)
    entry_bio.delete(0, tk.END)
    entry_fis.delete(0, tk.END)
    entry_ing.delete(0, tk.END)
    entry_nama.focus() # Fokus kembali ke entry nama

def refresh_data_table():
    """Mengambil semua data dari database dan menampilkannya di Treeview."""
    # Hapus data yang ada di tabel Treeview
    for item in tree.get_children():
        tree.delete(item)

    # Ambil data terbaru dari database
    try:
        conn = sqlite3.connect('prediksi.db')
        cursor = conn.cursor()
        cursor.execute("SELECT nama_siswa, biologi, fisika, inggris, prediksi_fakultas FROM nilai_siswa")
        rows = cursor.fetchall()
        
        # Masukkan data ke dalam Treeview
        for row in rows:
            tree.insert("", tk.END, values=row)
            
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Gagal mengambil data: {e}")
    finally:
        if conn:
            conn.close()

# --- 3. Setup GUI (Tkinter) ---

root = tk.Tk()
root.title("Input Nilai Siswa - SQLite")
root.geometry("800x400") # Ukuran jendela lebih besar untuk dua panel

# --- Main Layout dengan PanedWindow ---
# PanedWindow memungkinkan pengguna untuk mengubah ukuran panel
paned_window = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
paned_window.pack(fill=tk.BOTH, expand=True)

# --- Frame Kiri: Form Input ---
left_frame = ttk.LabelFrame(paned_window, text="Form Input", padding="15")
paned_window.add(left_frame, weight=1) # Memberi bobot agar frame bisa membesar

# --- Widgets di Left Frame ---
# Nama Siswa
ttk.Label(left_frame, text="Nama Siswa").grid(row=0, column=0, sticky=tk.W, pady=5)
entry_nama = ttk.Entry(left_frame, width=30)
entry_nama.grid(row=1, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))

# Nilai (0-100)
ttk.Label(left_frame, text="Nilai (0-100)").grid(row=2, column=0, sticky=tk.W, pady=5)

# Container untuk Entry nilai (Biologi, Fisika, Inggris)
nilai_frame = ttk.Frame(left_frame)
nilai_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))

# Biologi
ttk.Label(nilai_frame, text="Biologi").grid(row=0, column=0, padx=2, pady=5)
entry_bio = ttk.Entry(nilai_frame, width=8)
entry_bio.grid(row=0, column=1, padx=2, pady=5)

# Fisika
ttk.Label(nilai_frame, text="Fisika").grid(row=0, column=2, padx=2, pady=5)
entry_fis = ttk.Entry(nilai_frame, width=8)
entry_fis.grid(row=0, column=3, padx=2, pady=5)

# Inggris
ttk.Label(nilai_frame, text="Inggris").grid(row=0, column=4, padx=2, pady=5)
entry_ing = ttk.Entry(nilai_frame, width=8)
entry_ing.grid(row=0, column=5, padx=2, pady=5)

# --- Tombol Submit dan Clear ---
button_frame = ttk.Frame(left_frame)
button_frame.grid(row=4, column=0, columnspan=2, pady=15, sticky=(tk.W, tk.E))

submit_button = ttk.Button(button_frame, text="Submit", command=submit_data)
submit_button.pack(side=tk.LEFT, padx=5)

clear_button = ttk.Button(button_frame, text="Clear", command=clear_entries)
clear_button.pack(side=tk.LEFT, padx=5)


# --- Frame Kanan: Data Tersimpan ---
right_frame = ttk.LabelFrame(paned_window, text="Data Tersimpan", padding="15")
paned_window.add(right_frame, weight=2) # Memberi bobot lebih besar untuk tabel

# --- Tabel (Treeview) untuk menampilkan data ---
columns = ("Nama", "Biologi", "Fisika", "Inggris", "Prediksi Fakultas")
tree = ttk.Treeview(right_frame, columns=columns, show="headings", selectmode="browse")

# Mengatur heading kolom
for col in columns:
    tree.heading(col, text=col, anchor=tk.CENTER)
    tree.column(col, anchor=tk.CENTER, width=100 if col != "Prediksi Fakultas" else 150) # Lebar kolom

tree.pack(fill=tk.BOTH, expand=True)

# Menambahkan scrollbar jika data banyak
scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


# --- 4. Menjalankan Aplikasi ---

setup_database()
refresh_data_table() # Panggil saat start untuk mengisi tabel dengan data yang sudah ada
root.mainloop()