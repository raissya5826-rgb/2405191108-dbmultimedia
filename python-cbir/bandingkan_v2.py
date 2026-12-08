# bandingkan_v2.py
# Pengembangan Pertemuan 11: membandingkan skor DENGAN dan TANPA latar putih

import sys

import cv2
import numpy as np


def ekstrak_fitur(nama_file, abaikan_putih=False):
    gambar = cv2.imread(nama_file)
    if gambar is None:
        print("Gagal membaca", nama_file)
        exit()
    gambar = cv2.resize(gambar, (256, 256))
    hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)

    mask = None
    if abaikan_putih:
        # Hanya hitung piksel yang berwarna (saturasi >= 30).
        # Putih dan abu-abu punya saturasi rendah, jadi diabaikan.
        mask = cv2.inRange(hsv, (0, 30, 0), (180, 255, 255))

    hist = cv2.calcHist([hsv], [0, 1, 2], mask, [8, 8, 8], [0, 180, 0, 256, 0, 256])
    fitur = hist.flatten()
    total = fitur.sum()
    if total == 0:
        print("Tidak ada piksel berwarna di", nama_file)
        exit()
    return fitur / total


def cosine_similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


file1 = sys.argv[1] if len(sys.argv) > 1 else "pink.1.jpg"
file2 = sys.argv[2] if len(sys.argv) > 2 else "pink.2.jpg"

skor_biasa = cosine_similarity(ekstrak_fitur(file1), ekstrak_fitur(file2))
skor_tanpa_putih = cosine_similarity(
    ekstrak_fitur(file1, abaikan_putih=True),
    ekstrak_fitur(file2, abaikan_putih=True),
)

print(f"{file1} vs {file2}")
print(f"  Skor biasa            : {skor_biasa:.4f} ({skor_biasa * 100:.2f}%)")
print(f"  Skor tanpa latar putih: {skor_tanpa_putih:.4f} ({skor_tanpa_putih * 100:.2f}%)")