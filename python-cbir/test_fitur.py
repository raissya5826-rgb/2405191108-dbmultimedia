# test_fitur.py
# Latihan Pertemuan 11: mengubah SATU gambar menjadi deretan angka (feature vector)

import cv2
import numpy as np

# 1. Membaca gambar dari file
gambar = cv2.imread("sample.jpg")

if gambar is None:
    print("Gambar tidak ditemukan! Pastikan file sample.jpg ada di folder ini.")
    exit()

print("Ukuran asli gambar :", gambar.shape)  # (tinggi, lebar, 3 kanal warna)

# 2. Menyeragamkan ukuran gambar menjadi 256 x 256 piksel
gambar = cv2.resize(gambar, (256, 256))
print("Ukuran setelah resize:", gambar.shape)

# 3. Mengubah ruang warna BGR (bawaan OpenCV) menjadi HSV
hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)

# 4. Menghitung histogram warna 3 dimensi: 8 bagian H x 8 bagian S x 8 bagian V
hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])

# 5. Meratakan histogram menjadi satu baris angka (512 angka)
fitur = hist.flatten()

# 6. Normalisasi: setiap angka dibagi jumlah seluruh piksel
#    sehingga isinya menjadi "persentase piksel" dan totalnya = 1
fitur = fitur / fitur.sum()

print("Jumlah fitur      :", len(fitur))
print("Total nilai fitur :", round(float(fitur.sum()), 4))
print("10 fitur pertama  :", np.round(fitur[:10], 4))

# 7. Melihat 5 kelompok warna yang paling banyak muncul di gambar
lima_terbesar = np.argsort(fitur)[::-1][:5]
print("5 bin warna paling dominan:")
for nomor_bin in lima_terbesar:
    print(f"  bin ke-{nomor_bin}: {fitur[nomor_bin] * 100:.2f}% piksel")