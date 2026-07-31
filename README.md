# FISS Executive Dashboard v2

Dashboard web berbasis Python–Streamlit untuk membantu pimpinan Fakultas Ilmu Seni dan Sastra memantau:

1. Executive Summary
2. Penerimaan Mahasiswa Baru
3. RKAT dan Keuangan
4. Sumber Daya Manusia
5. Akademik
6. Penelitian, Pengabdian, dan Luaran
7. Akreditasi dan IKU
8. Pusat Data dan Kamus Indikator

> Seluruh data bawaan adalah data simulasi untuk demonstrasi sistem.

## Menjalankan di MacBook

### Cara termudah

1. Ekstrak ZIP.
2. Klik kanan `instalasi_awal_mac.command` lalu pilih **Open**.
3. Setelah instalasi selesai, klik kanan `jalankan_dashboard_mac.command` lalu pilih **Open**.
4. Dashboard terbuka di `http://localhost:8501`.

Jika macOS menolak menjalankan file:

```bash
cd ~/Downloads/FISS_Executive_Dashboard_v2
chmod +x instalasi_awal_mac.command jalankan_dashboard_mac.command
./instalasi_awal_mac.command
./jalankan_dashboard_mac.command
```

### Cara melalui Terminal

```bash
cd ~/Downloads/FISS_Executive_Dashboard_v2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Hentikan dashboard dengan `Control + C`.

## Mengganti Data

Berkas data berada di folder `data/`. Setiap halaman juga menyediakan menu unggah CSV atau Excel pada sidebar.

Jangan mengubah nama kolom sebelum kode dashboard disesuaikan.

## Struktur Proyek

```text
FISS_Executive_Dashboard_v2/
├── app.py
├── utils.py
├── pages/
├── data/
├── .streamlit/config.toml
├── requirements.txt
├── instalasi_awal_mac.command
└── jalankan_dashboard_mac.command
```

## Catatan Keamanan

Versi ini belum memiliki login dan masih cocok untuk prototipe lokal. Jangan mempublikasikan data keuangan, mahasiswa, atau SDM yang bersifat internal ke internet sebelum tersedia sistem autentikasi, hak akses, serta persetujuan institusi.
