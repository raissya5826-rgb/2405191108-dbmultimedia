# visualisasi.py
# Pengembangan Pertemuan 11: menggambar histogram HSV (512 fitur) dari satu atau beberapa gambar

import sys

import cv2
import numpy as np
import matplotlib

matplotlib.use("Agg")  # simpan ke file saja, tidak membuka jendela
import matplotlib.pyplot as plt


def ekstrak_fitur(nama_file):
    gambar = cv2.imread(nama_file)
    if gambar is None:
        print("Gagal membaca", nama_file)
        exit()
    gambar = cv2.resize(gambar, (256, 256))
    hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])
    fitur = hist.flatten()
    return fitur / fitur.sum(), gambar


# Daftar gambar diambil dari perintah; kalau kosong, pakai sample.jpg
daftar = sys.argv[1:] or ["sample.jpg"]

fig, axes = plt.subplots(
    len(daftar), 2,
    figsize=(10, 2.6 * len(daftar)),
    gridspec_kw={"width_ratios": [1, 3]},
    squeeze=False,
)

for i, nama in enumerate(daftar):
    fitur, gambar = ekstrak_fitur(nama)

    # OpenCV memakai BGR, matplotlib memakai RGB, jadi dikonversi dulu agar warnanya benar
    axes[i][0].imshow(cv2.cvtColor(gambar, cv2.COLOR_BGR2RGB))
    axes[i][0].set_title(nama, fontsize=9)
    axes[i][0].axis("off")

    axes[i][1].bar(range(512), fitur, width=1.0, color="tab:red")
    axes[i][1].set_xlim(0, 511)
    axes[i][1].set_ylabel("proporsi piksel")
    axes[i][1].set_title(f"Histogram HSV {nama} (512 bin)", fontsize=10)

axes[-1][1].set_xlabel("nomor bin (0 - 511)")
plt.tight_layout()
plt.savefig("hasil_histogram.png", dpi=120)
print("Tersimpan: hasil_histogram.png")