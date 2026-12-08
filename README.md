# Aplikasi Deteksi Kanker Kulit (CNN – HAM10000)

Kelompok MPTI – Informatika FMIPA Universitas Udayana.

Aplikasi web Streamlit untuk mengklasifikasikan citra dermatoskopi ke 7 kategori HAM10000
(akiec, bcc, bkl, df, mel, nv, vasc) memakai model MobileNetV2 transfer learning, lalu
menentukan status berpotensi kanker (mel, bcc, akiec).

Fitur: login/daftar, upload JPG/JPEG + pratinjau, hasil klasifikasi + probabilitas,
riwayat dengan pencarian/filter tanggal dan lihat detail. Data disimpan di SQLite.

## Menjalankan lokal
```
pip install -r requirements.txt
streamlit run app.py
```

> Hasil aplikasi ini bukan diagnosis medis.
