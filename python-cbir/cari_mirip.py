# cari_mirip.py
# Pengembangan Pertemuan 11: mencari gambar paling mirip dari sebuah folder
# Pemakaian:
#   python cari_mirip.py pink.1.jpg
#   python cari_mirip.py pink.1.jpg --tanpa-putih

import os
import sys

import cv2
import numpy as np

FOLDER = "gambar_uji"
EKSTENSI = (".jpg", ".jpeg", ".png")

tanpa_putih = "--tanpa-putih" in sys.argv
argumen = [a for a in sys.argv[1:] if not a.startswith("--")]
query = argumen[0] if argumen else "pink.1.jpg"


def ekstrak_fitur(nama_file):
    gambar = cv2.imread(nama_file)
    if gambar is None:
        return None
    gambar = cv2.resize(gambar, (256, 256))
    hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)

    mask = None
    if tanpa_putih:
        mask = cv2.inRange(hsv, (0, 30, 0), (180, 255, 255))

    hist = cv2.calcHist([hsv], [0, 1, 2], mask, [8, 8, 8], [0, 180, 0, 256, 0, 256])
    fitur = hist.flatten()
    total = fitur.sum()
    if total == 0:
        return None
    return fitur / total


def cosine_similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


fitur_query = ekstrak_fitur(query)
if fitur_query is None:
    print("Gambar yang dicari tidak bisa dibaca:", query)
    exit()

if not os.path.isdir(FOLDER):
    print(f"Folder {FOLDER} belum ada. Buat folder itu lalu isi dengan gambar.")
    exit()

hasil = []
for nama in os.listdir(FOLDER):
    if not nama.lower().endswith(EKSTENSI):
        continue
    fitur = ekstrak_fitur(os.path.join(FOLDER, nama))
    if fitur is None:
        continue
    hasil.append((nama, cosine_similarity(fitur_query, fitur)))

if not hasil:
    print(f"Folder {FOLDER} tidak berisi gambar jpg/jpeg/png.")
    exit()

hasil.sort(key=lambda x: x[1], reverse=True)

mode = "TANPA latar putih" if tanpa_putih else "biasa"
print(f"Gambar yang dicari : {query} (mode {mode})")
print(f"Dibandingkan dengan {len(hasil)} gambar di folder {FOLDER}")
print()
print("5 gambar paling mirip:")
for urutan, (nama, skor) in enumerate(hasil[:5], start=1):
    print(f"  {urutan}. {nama:<30} {skor * 100:6.2f}%")