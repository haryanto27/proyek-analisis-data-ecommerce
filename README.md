# E-Commerce Public Dataset Analysis & Dashboard

Proyek akhir analisis data e-commerce (periode Januari 2017 – Agustus 2018) mencakup eksplorasi performa kategori produk, ketepatan waktu pengiriman terhadap ulasan pelanggan, sebaran geografis, dan segmentasi pelanggan menggunakan RFM Analysis.

## Struktur Direktori
- `dashboard/dashboard.py`: Kode aplikasi dashboard interaktif berbasis Streamlit.
- `dashboard/main_data.csv`: Dataset bersih hasil pengolahan dari notebook analisis.
- `data/`: Dataset mentah E-Commerce Public Dataset.
- `notebook.ipynb`: Jupyter Notebook berisi seluruh proses Data Wrangling, EDA, Visualisasi, dan Analisis Lanjutan.
- `requirements.txt`: Daftar library Python yang dibutuhkan.
- `url.txt`: Tautan dashboard yang telah di-deploy ke Streamlit Community Cloud.

## Cara Menjalankan Dashboard di Lokal
1. Instal seluruh dependensi:
   ```bash
   pip install -r requirements.txt