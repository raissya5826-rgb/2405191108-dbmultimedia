# app_dev.py
# Pengembangan Pertemuan 12: versi lanjutan server Flask (port 5001)
# app.py yang asli tidak diubah supaya tetap dipakai di Pertemuan 13.

import os
from importlib.metadata import version

import cv2
import numpy as np
from flask import Flask, request, jsonify

app = Flask(__name__)
app.json.sort_keys = False  # urutan JSON sesuai urutan penulisan
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # batas upload 2 MB

EKSTENSI_BOLEH = {".jpg", ".jpeg", ".png"}


def ekstrak_fitur(data_gambar, tanpa_putih=False):
    """Mengubah bytes gambar menjadi 512 angka histogram HSV."""
    array = np.frombuffer(data_gambar, dtype=np.uint8)
    gambar = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if gambar is None:
        raise ValueError("File bukan gambar yang valid")

    gambar = cv2.resize(gambar, (256, 256))
    hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)

    mask = None
    if tanpa_putih:
        # Hanya hitung piksel berwarna (saturasi >= 30)
        mask = cv2.inRange(hsv, (0, 30, 0), (180, 255, 255))

    hist = cv2.calcHist([hsv], [0, 1, 2], mask, [8, 8, 8], [0, 180, 0, 256, 0, 256])
    fitur = hist.flatten()
    total = fitur.sum()
    if total == 0:
        raise ValueError("Gambar tidak memiliki piksel berwarna (semuanya putih atau abu-abu)")
    return fitur / total


@app.errorhandler(413)
def terlalu_besar(e):
    return jsonify({"success": False, "message": "Ukuran file melebihi batas 2 MB"}), 413


@app.route("/", methods=["GET"])
def beranda():
    return jsonify({"success": True, "message": "Server CBIR Python (versi pengembangan) berjalan"})


@app.route("/info", methods=["GET"])
def info():
    return jsonify({
        "success": True,
        "versi": {
            "opencv": cv2.__version__,
            "numpy": np.__version__,
            "flask": version("flask"),
        },
        "pengaturan": {
            "jumlah_fitur": 512,
            "bin_hsv": [8, 8, 8],
            "ukuran_resize": [256, 256],
            "batas_upload_mb": 2,
            "format_diterima": sorted(EKSTENSI_BOLEH),
            "endpoint": ["GET /", "GET /info", "GET /uji", "POST /extract"],
        },
    })


@app.route("/extract", methods=["POST"])
def extract():
    if "image" not in request.files:
        return jsonify({"success": False, "message": "File dengan nama 'image' tidak ditemukan"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"success": False, "message": "Tidak ada file yang dipilih"}), 400

    ekstensi = os.path.splitext(file.filename)[1].lower()
    if ekstensi not in EKSTENSI_BOLEH:
        return jsonify({"success": False, "message": "Format file harus jpg, jpeg, atau png"}), 400

    # Parameter opsional: tanpa_putih=1 (bisa lewat form atau alamat)
    nilai = request.form.get("tanpa_putih") or request.args.get("tanpa_putih") or "0"
    tanpa_putih = nilai in ("1", "true", "ya")

    data = file.read()
    try:
        fitur = ekstrak_fitur(data, tanpa_putih)
    except ValueError as e:
        return jsonify({"success": False, "message": str(e)}), 400

    # 5 bin warna paling dominan
    urut = np.argsort(fitur)[::-1][:5]
    bin_dominan = [{"bin": int(i), "persen": round(float(fitur[i]) * 100, 2)} for i in urut]

    return jsonify({
        "success": True,
        "mode": "tanpa_putih" if tanpa_putih else "biasa",
        "filename": file.filename,
        "ukuran_byte": len(data),
        "dimensions": len(fitur),
        "bin_dominan": bin_dominan,
        "features": [round(float(n), 6) for n in fitur],
    })


# Awalan r (raw string) WAJIB ada: supaya \n di dalam JavaScript tidak diubah Python
HALAMAN_UJI = r"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Uji API Ekstraksi Fitur</title>
<style>
  body { font-family: Arial, sans-serif; max-width: 760px; margin: 30px auto; padding: 0 16px; color: #222; }
  h2 { color: #1F4E79; }
  form { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; margin-bottom: 16px; }
  button { background: #0d6efd; color: white; border: 0; padding: 8px 16px; border-radius: 6px; cursor: pointer; }
  #hasil { white-space: pre; font-family: Consolas, monospace; background: #f4f6f8; padding: 12px; border-radius: 6px; min-height: 40px; }
  #pratinjau { max-width: 220px; margin: 12px 0; display: none; border-radius: 6px; }
  canvas { width: 100%; max-width: 720px; border: 1px solid #ccc; border-radius: 6px; margin-top: 12px; }
</style>
</head>
<body>
<h2>Uji API Ekstraksi Fitur (CBIR)</h2>
<form id="form">
  <input type="file" id="berkas" accept="image/*" required>
  <label><input type="checkbox" id="tanpaPutih"> Abaikan latar putih</label>
  <button type="submit">Ekstrak Fitur</button>
</form>
<img id="pratinjau" alt="pratinjau">
<div id="hasil">Pilih gambar lalu klik Ekstrak Fitur.</div>
<canvas id="grafik" width="720" height="180"></canvas>

<script>
  const berkasInput = document.getElementById('berkas');
  const hasil = document.getElementById('hasil');
  const kanvas = document.getElementById('grafik');

  berkasInput.addEventListener('change', function () {
    const f = berkasInput.files[0];
    const img = document.getElementById('pratinjau');
    if (f) { img.src = URL.createObjectURL(f); img.style.display = 'block'; }
  });

  function gambarGrafik(fitur) {
    const g = kanvas.getContext('2d');
    g.clearRect(0, 0, kanvas.width, kanvas.height);
    const maks = Math.max.apply(null, fitur);
    const lebar = kanvas.width / fitur.length;
    g.fillStyle = '#d9534f';
    fitur.forEach(function (v, i) {
      const tinggi = (v / maks) * (kanvas.height - 10);
      g.fillRect(i * lebar, kanvas.height - tinggi, Math.max(lebar, 1), tinggi);
    });
  }

  document.getElementById('form').addEventListener('submit', async function (e) {
    e.preventDefault();
    const data = new FormData();
    data.append('image', berkasInput.files[0]);
    data.append('tanpa_putih', document.getElementById('tanpaPutih').checked ? '1' : '0');
    hasil.textContent = 'Memproses...';
    try {
      const res = await fetch('/extract', { method: 'POST', body: data });
      const json = await res.json();
      if (!json.success) {
        hasil.textContent = 'Gagal (status ' + res.status + '): ' + json.message;
        kanvas.getContext('2d').clearRect(0, 0, kanvas.width, kanvas.height);
        return;
      }
      let teks = 'Berhasil (status ' + res.status + ')\n';
      teks += 'File     : ' + json.filename + ' (' + json.ukuran_byte + ' byte)\n';
      teks += 'Mode     : ' + json.mode + '\n';
      teks += 'Dimensi  : ' + json.dimensions + ' fitur\n';
      teks += '5 bin warna paling dominan:\n';
      json.bin_dominan.forEach(function (b) {
        teks += '  bin ke-' + b.bin + ': ' + b.persen + '% piksel\n';
      });
      hasil.textContent = teks;
      gambarGrafik(json.features);
    } catch (err) {
      hasil.textContent = 'Tidak bisa menghubungi server.';
    }
  });
</script>
</body>
</html>"""


@app.route("/uji", methods=["GET"])
def halaman_uji():
    return HALAMAN_UJI


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)