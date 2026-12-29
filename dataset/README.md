# Dataset: keluhan konsumen keuangan CFPB

Folder ini berisi dokumentasi dataset. Berkas datanya **tidak disimpan di repo** karena ukurannya besar; unduh dan bentuk ulang dengan notebook.

## Pengetahuan umum

**CFPB** (Consumer Financial Protection Bureau) adalah lembaga pemerintah Amerika Serikat yang melindungi konsumen produk keuangan. Keluhan konsumen tentang bank, kartu kredit, pinjaman, laporan kredit, dan lainnya diteruskan ke perusahaan terkait, lalu dicatat di **Consumer Complaint Database** yang terbuka untuk umum.

| Hal | Keterangan |
|---|---|
| Penerbit | Consumer Financial Protection Bureau |
| Bahasa | Inggris |
| Satu baris | satu keluhan |
| Target klasifikasi | kolom `Product` |
| Teks masukan | kolom `Consumer complaint narrative` (cerita konsumen dengan kata-katanya sendiri) |

### Sumber

| Sumber | Isi | Alamat |
|---|---|---|
| Consumer Complaint Database | seluruh keluhan | https://www.consumerfinance.gov/data-research/consumer-complaints/ |
| Narratives Archive | keluhan beserta teks narasi | https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/ |

Dua sumber dipakai karena CFPB berhenti menerbitkan teks narasi pada Agustus 2026; teks lama hanya tersedia di arsip.

### Kolom yang dipakai

| Kolom | Arti | Dipakai model |
|---|---|---|
| `Complaint ID` | nomor unik keluhan | tidak (pelacakan dan pemisahan data) |
| `Date received` | tanggal keluhan diterima | tidak |
| `Product` | jenis produk keuangan | ya, sebagai label |
| `Consumer complaint narrative` | teks keluhan | ya, sebagai masukan |
| `Sub-product`, `Issue`, `Company`, `State` | rincian keluhan | tidak; `Issue` dan `Company` bisa membocorkan label |

### Hal yang perlu diketahui

- **Sensor.** Data pribadi di teks disamarkan menjadi `XXXX` atau `XX/XX/XXXX`.
- **Tidak semua keluhan punya teks.** Teks hanya terbit bila konsumen mengizinkan.
- **Bukan sampel acak** dari pengalaman semua konsumen, dan isi keluhan adalah pernyataan konsumen, bukan fakta yang sudah dibuktikan.
- **Sangat tidak seimbang.** Sekitar 89% keluhan pada rentang proyek ini adalah Credit reporting.
- **Banyak surat templat.** Teks yang hampir sama dikirim berulang, sehingga perlu deduplikasi.

## Dataset yang dipakai proyek ini

Rentang: 27 Desember 2023 sampai 27 Desember 2026. Teks narasi tersedia sampai 11 Agustus 2026.

| Berkas | Isi | Jumlah baris | Dibuat oleh |
|---|---|---|---|
| `keluhan_3tahun.parquet` | semua keluhan, tanpa teks (sekitar 127 MB) | 15.614.850 | notebook 01 |
| `narasi_3tahun.parquet` | keluhan yang punya teks | 2.164.539 | notebook 02 |
| `train.parquet` | data latih | 44.100 | notebook 05 |
| `val.parquet` | data validasi | 9.450 | notebook 05 |
| `test.parquet` | data uji | 9.450 | notebook 05 |

### Format data model

`train.parquet`, `val.parquet`, dan `test.parquet` memiliki kolom yang sama:

| Kolom | Tipe | Contoh (ilustrasi, bukan data asli) |
|---|---|---|
| `id` | teks | `1234567` |
| `tanggal` | teks | `2025-03-14` |
| `text` | teks | `The bank charged me two overdraft fees even though my deposit had cleared.` |
| `label` | teks | `Bank account and transfer` |

Daftar 9 label dan pemetaannya dari 11 kategori asli ada di [README utama](../README.md#taksonomi-label).

### Tahapan pembentukan

| Tahap | Jumlah teks |
|---|---|
| Teks awal | 2.164.539 |
| Minimal 10 kata | 2.146.878 |
| Buang teks sama dengan label berbeda | 1.887.085 |
| Buang duplikat | 1.036.793 |
| Satu teks per templat | 862.178 |
| Seimbangkan 7.000 per kelas | 63.000 |

Sebelum penyeimbangan, sebagian teks disisihkan untuk mengukur kemiripan antar kategori supaya tidak ikut ke data uji. Pembagian 70/15/15 dilakukan secara stratified dengan seed 42.

## Cara mendapatkan dataset

1. Buka Kaggle, buat notebook, dan aktifkan **Internet** (tidak perlu GPU).
2. Jalankan `notebook/01_data_utama.ipynb` dan `02_arsip_narasi.ipynb` untuk mengunduh data, lalu `03_pemeriksaan_hasil.ipynb` untuk memeriksanya.
3. Jalankan `05_preprocessing.ipynb` dengan keluaran langkah 2 sebagai input. Hasilnya ada di folder `data/`.
4. Salin berkas `.parquet` ke folder ini bila ingin dipakai lokal.

CFPB dapat mengubah atau memindahkan berkasnya sewaktu-waktu, sehingga hasil unduhan ulang bisa berbeda.

## Cara menuliskan dataset di laporan

**Contoh paragraf:**

> Penelitian ini menggunakan Consumer Complaint Database yang diterbitkan Consumer Financial Protection Bureau (CFPB). Data mencakup keluhan 27 Desember 2023 sampai 27 Desember 2026, dengan teks narasi tersedia sampai 11 Agustus 2026. Setelah pembersihan dan deduplikasi, 11 kategori produk digabung menjadi 9 kelas dan diseimbangkan menjadi 63.000 teks (7.000 per kelas), lalu dibagi 70% data latih, 15% validasi, dan 15% uji.

**Sitasi APA:**

> Consumer Financial Protection Bureau. (2026). *Consumer Complaint Database* [Data set]. Retrieved December 27, 2026, from https://www.consumerfinance.gov/data-research/consumer-complaints/

**Sitasi IEEE:**

> Consumer Financial Protection Bureau, "Consumer Complaint Database." [Online]. Available: https://www.consumerfinance.gov/data-research/consumer-complaints/. [Accessed: Dec. 27, 2026].

Sesuaikan tanggal akses dengan tanggal Anda mengunduh data.
