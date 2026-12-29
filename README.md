# 💬 Klasifikasi Keluhan Konsumen Keuangan (CFPB)
### Komparasi Model Zero-Shot dan Finetuned Berbasis Transformer

[![Live Demo](https://img.shields.io/badge/Live_Demo-uap--ml.dikameo.my.id-black)](https://uap-ml.dikameo.my.id/)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-CPU-orange.svg)](https://pytorch.org/)
[![Transformers 5.13+](https://img.shields.io/badge/Transformers-5.13+-yellow.svg)](https://huggingface.co/docs/transformers)

<div align="center">
  <img src="https://img.shields.io/badge/Akurasi-82.8%25-brightgreen" alt="Akurasi terbaik">
  <img src="https://img.shields.io/badge/Model-4-blue" alt="Jumlah model">
  <img src="https://img.shields.io/badge/Kelas-9-purple" alt="Jumlah kelas">
</div>

---

## 📋 Daftar Isi
- [Ringkasan](#-ringkasan)
- [Dataset](#-dataset)
- [Arsitektur Model](#-arsitektur-model)
- [Perbandingan Performa](#-perbandingan-performa)
- [Performa per Kelas](#-performa-per-kelas)
- [Analisis Kesalahan](#-analisis-kesalahan)
- [Fitur Utama](#-fitur-utama)
- [Instalasi](#-instalasi)
- [Penggunaan](#-penggunaan)
- [Live Demo](#-live-demo)
- [Struktur Proyek](#-struktur-proyek)
- [Teknologi](#-teknologi)
- [Pengembangan Lanjutan](#-pengembangan-lanjutan)
- [Referensi](#-referensi)
- [Kontributor](#-kontributor)

---

## 🎯 Ringkasan

Proyek ini mengklasifikasikan teks keluhan konsumen keuangan ke dalam **9 kategori**, lalu membandingkan empat model transformer: dua **zero-shot** (DeBERTa-v3, DistilBERT) dan dua **finetuned** (FinBERT, BERT).

### 🧩 Latar Belakang
Consumer Financial Protection Bureau (CFPB) menerima jutaan keluhan, dan tiap keluhan perlu masuk ke kategori yang tepat. Model finetuned butuh banyak data berlabel dan harus dilatih ulang saat kategori berubah. Model zero-shot tidak memerlukan itu, tetapi ketepatannya belum tentu setara.

### 📌 Tujuan
- Mengukur selisih kinerja model zero-shot dan finetuned pada keluhan keuangan.
- Menguji apakah FinBERT (domain keuangan) lebih baik daripada BERT umum.
- Melihat pengaruh augmentasi teks terhadap hasil.
- Menyediakan aplikasi web untuk mencoba keempat model, lengkap dengan penjelasan pengaruh kata.

### 🎓 Konteks Akademik
- **Mata kuliah**: Praktikum Machine Learning, Semester 7
- **Institusi**: _[isi nama universitas]_
- **Jenis proyek**: Ujian Akhir Praktikum (UAP)

### 🌟 Sorotan
- ✅ Empat model transformer diuji pada data uji yang sama
- ✅ Uji signifikansi McNemar antar model
- ✅ Analisis kesalahan per kelas
- ✅ Aplikasi web dengan sorotan kata yang memengaruhi prediksi
- ✅ Uji kategori baru tanpa pelatihan ulang (zero-shot)

---

## 📊 Dataset

### Informasi Dataset
- **Sumber**: [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) dan arsip narasinya
- **Periode**: keluhan 27 Desember 2023 sampai 27 Desember 2026 (teks narasi hanya sampai 11 Agustus 2026)
- **Total teks model**: 63.000, seimbang 7.000 per kategori
- **Bahasa**: Inggris
- **Panjang maksimum**: 256 token

Penjelasan lengkap, format berkas, cara mendapatkan, dan cara mensitasinya ada di [dataset/README.md](dataset/README.md).

### Distribusi Kelas

| No | Kelas | Latih | Validasi | Uji | Total |
|---|---|---|---|---|---|
| 0 | Bank account and transfer | 4.900 | 1.050 | 1.050 | 7.000 |
| 1 | Credit card | 4.900 | 1.050 | 1.050 | 7.000 |
| 2 | Credit reporting | 4.900 | 1.050 | 1.050 | 7.000 |
| 3 | Debt collection and management | 4.900 | 1.050 | 1.050 | 7.000 |
| 4 | Mortgage | 4.900 | 1.050 | 1.050 | 7.000 |
| 5 | Payday and personal loan | 4.900 | 1.050 | 1.050 | 7.000 |
| 6 | Prepaid card | 4.900 | 1.050 | 1.050 | 7.000 |
| 7 | Student loan | 4.900 | 1.050 | 1.050 | 7.000 |
| 8 | Vehicle loan or lease | 4.900 | 1.050 | 1.050 | 7.000 |
| | **Total** | **44.100** | **9.450** | **9.450** | **63.000** |

### 🏷️ Taksonomi Label

Label berasal dari kolom `Product` pada data CFPB. Sebelas kategori asal diringkas namanya, lalu dua pasang yang sering tertukar (rata-rata minimal 10% pada model sederhana TF-IDF + regresi logistik) digabung.

| Kelas (label model) | Nilai `Product` asal di CFPB | Deskripsi untuk zero-shot |
|---|---|---|
| Bank account and transfer | Checking or savings account; Money transfer, virtual currency, or money service | a bank account or a money transfer |
| Credit card | Credit card | a credit card |
| Credit reporting | Credit reporting or other personal consumer reports | a credit report or credit score |
| Debt collection and management | Debt collection; Debt or credit management | debt collection or debt relief services |
| Mortgage | Mortgage | a mortgage or home loan |
| Payday and personal loan | Payday loan, title loan, personal loan, or advance loan | a payday loan or personal loan |
| Prepaid card | Prepaid card | a prepaid card or gift card |
| Student loan | Student loan | a student loan |
| Vehicle loan or lease | Vehicle loan or lease | a car loan or vehicle lease |

```mermaid
flowchart LR
    A1["Checking or savings account"] --> K0["Bank account and transfer"]
    A2["Money transfer, virtual currency, or money service"] --> K0
    B1["Debt collection"] --> K3["Debt collection and management"]
    B2["Debt or credit management"] --> K3
    C["7 kategori lainnya"] --> K7["7 kelas tanpa penggabungan"]
```

![Kemiripan kosakata, persentase tertukar, dan dendrogram 11 kategori](docs/label_kemiripan.png)

Hanya dua pasang yang melewati batas 10%: Bank account + Money transfer (14,0% tertukar) dan Debt collection + Debt or credit management (11,6%). Credit reporting dan Debt collection tertukar 10,2%, tetapi tidak digabung karena yang dibandingkan adalah rata-rata terhadap kelompok Debt collection + Debt or credit management (8,3%).

![Jumlah teks per kelas baru dan confusion matrix model sederhana setelah digabung](docs/label_setelah_gabung.png)

Penggabungan menaikkan macro-F1 model sederhana tersebut dari 0,740 menjadi 0,786. Kenaikan itu karena soalnya menjadi lebih mudah, bukan karena modelnya lebih baik.

### 📈 Eksplorasi Data (EDA)

**Sebaran seluruh keluhan** (15,6 juta, 11 kategori asli)

![Jumlah keluhan per kategori, issue, dan perusahaan](docs/eda_semua_keluhan.png)

Data asli sangat tidak seimbang: Credit reporting mencakup 89,4% keluhan. Kolom Issue dan Company tidak dipakai sebagai masukan model karena bisa membocorkan label.

**Ketersediaan teks narasi**

![Keluhan per bulan dan persentase yang memiliki teks](docs/eda_ketersediaan_teks.png)

Hanya sebagian keluhan yang memiliki teks, karena teks terbit bila konsumen mengizinkan. Keluhan berteks juga bukan sampel acak: porsi Credit reporting di antaranya 71,8%, dibanding 89,4% pada seluruh keluhan.

**Panjang teks dan sebaran waktu**

![Jumlah kata per kelas dan sebaran waktu](docs/eda_panjang_dan_waktu.png)

Median panjang teks 119 kata (Credit reporting) sampai 213 kata (Mortgage). Sekitar 38,9% teks diperkirakan melewati 256 token sehingga terpotong, paling banyak pada Mortgage (53,6%).

**Kata khas tiap kelas** (persentase keluhan di kelas itu yang memuat kata tersebut)

| Kelas | Kata khas |
|---|---|
| Bank account and transfer | account (74%), bank (43%), money (41%), funds (39%) |
| Credit card | credit (70%), card (65%), account (60%), charge (24%) |
| Credit reporting | credit (82%), report (71%), information (55%), reporting (54%) |
| Debt collection and management | credit (60%), debt (52%), report (34%), collection (28%) |
| Mortgage | mortgage (72%), loan (56%), payment (51%), home (33%) |
| Payday and personal loan | loan (63%), payment (39%), payments (34%), company (33%) |
| Prepaid card | card (76%), use (36%), money (35%), gift (31%) |
| Student loan | loan (66%), student (53%), loans (51%), payments (40%) |
| Vehicle loan or lease | vehicle (49%), loan (48%), payment (46%), car (36%) |

### ⚖️ Pembersihan dan Penyeimbangan
- Sensor CFPB (`XXXX`) dan spasi berlebih dihapus.
- Teks di bawah 10 kata dibuang.
- Teks templat dan teks berlabel ganda dideduplikasi.
- Tiap kelas diambil 7.000 teks (undersampling), sehingga tidak perlu class weight.
- Augmentasi pada 30% data latih (lihat di bawah).

### 🔄 Pipeline

```mermaid
flowchart TD
    A["Unduh data CFPB<br/>(notebook 01-03)"] --> B["Preprocessing<br/>hapus sensor, teks pendek, duplikat<br/>(notebook 04-05)"]
    B --> C["Gabung kategori: 11 menjadi 9<br/>seimbangkan 7.000 teks per kelas"]
    C --> D["Split stratified<br/>44.100 latih / 9.450 validasi / 9.450 uji"]
    D --> E["Eksplorasi dan uji kelayakan<br/>(notebook 06-07)"]
    E --> F["Augmentasi data latih<br/>(notebook 08)"]
    F --> G["Finetuning FinBERT dan BERT<br/>4 run, early stopping<br/>(notebook 09-10)"]
    D --> H["Zero-shot DeBERTa-v3 dan DistilBERT<br/>tanpa training<br/>(notebook 11)"]
    G --> I["Evaluasi pada data uji yang sama<br/>metrik, confusion matrix, uji McNemar<br/>(notebook 11-12)"]
    H --> I
    I --> J["Ekspor bobot .pt<br/>(notebook 13)"]
```

---

## 🧠 Arsitektur Model

### 1️⃣ DeBERTa-v3 (Zero-Shot)

```
Teks keluhan + 9 hipotesis
    ↓
Tokenizer (maks. 256 token, hanya keluhan yang dipotong)
    ↓
DeBERTa-v3-base (sudah dilatih pada tugas NLI)
    ↓
Skor entailment tiap hipotesis
    ↓
Softmax antar 9 kategori → kategori tertinggi
```

- **Checkpoint**: `MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli`
- **Hipotesis**: *"This consumer complaint is about {deskripsi kategori}."*
- **Parameter**: sekitar 184 juta
- **Training**: tidak ada
- **Kelebihan**: kategori baru bisa diuji tanpa pelatihan ulang

---

### 2️⃣ DistilBERT (Zero-Shot)

Alurnya sama dengan DeBERTa-v3, dengan backbone yang lebih kecil.

- **Checkpoint**: `typeform/distilbert-base-uncased-mnli`
- **Parameter**: sekitar 67 juta
- **Training**: tidak ada
- **Kelebihan**: lebih ringan dan sekitar 3,5 kali lebih cepat daripada DeBERTa-v3

---

### 3️⃣ FinBERT (Finetuned)

```
Teks keluhan
    ↓
Tokenizer (maks. 256 token)
    ↓
Encoder BERT (bobot awal ProsusAI/finbert)
    ↓
Lapisan klasifikasi 9 kelas → softmax
```

- **Checkpoint awal**: `ProsusAI/finbert` (BERT yang dilatih pada teks keuangan)
- **Parameter**: sekitar 109,5 juta

---

### 4️⃣ BERT (Finetuned)

Arsitekturnya sama dengan FinBERT, dengan bobot awal BERT umum.

- **Checkpoint awal**: `bert-base-uncased`
- **Parameter**: sekitar 109,5 juta

---

### ⚙️ Konfigurasi Finetuning

| Pengaturan | Nilai |
|---|---|
| Learning rate | 2e-5 |
| Weight decay | 0,01 |
| Warmup | 0,36 epoch |
| Batch | 32 per GPU, fp16 |
| Panjang maksimum | 256 token |
| Epoch | maksimum 20, early stopping patience 2 (macro-F1 validasi) |
| Seed | 42 |
| Perangkat | 2 x Tesla T4 (Kaggle) |

**Augmentasi.** 30% data latih diberi penghapusan kata acak (peluang 10%) dan penukaran kata bersebelahan, lalu ditambahkan ke data asli. Tiap model dilatih dua kali (dengan dan tanpa augmentasi). Aplikasi memakai versi augmentasi.

---

## 📊 Perbandingan Performa

### 🏆 Hasil pada Data Uji (9.450 teks)

| Model | Akurasi | Precision | Recall | F1 macro | Parameter | Waktu training | ms/teks* |
|---|---|---|---|---|---|---|---|
| **BERT + augmentasi** | **82,8%** | 83,0% | 82,8% | **82,8%** | 109,5 juta | 132 menit | 3,0 |
| **FinBERT tanpa augmentasi** | 82,8% | 83,0% | 82,8% | 82,8% | 109,5 juta | 105 menit | 3,0 |
| **FinBERT + augmentasi** | 82,7% | 83,0% | 82,7% | 82,8% | 109,5 juta | 132 menit | 3,0 |
| **BERT tanpa augmentasi** | 82,6% | 82,8% | 82,6% | 82,6% | 109,5 juta | 105 menit | 3,0 |
| **DeBERTa-v3 zero-shot** | 46,1% | 61,3% | 46,1% | 43,2% | 184 juta | tidak ada | 50,9 |
| **DistilBERT zero-shot** | 27,6% | 31,0% | 27,6% | 27,2% | 67 juta | tidak ada | 14,7 |

\* Diukur di satu GPU dengan batch 64. Di CPU jauh lebih lambat.

### 📈 Visualisasi Akurasi
```
BERT (aug)         █████████████████████████████████████████  82,8%
FinBERT (aug)      █████████████████████████████████████████  82,7%
DeBERTa-v3 (ZS)    ███████████████████████                    46,1%
DistilBERT (ZS)    ██████████████                             27,6%
```

### 💻 Kurva Training

![Kurva macro-F1 dan cross-entropy](docs/kurva_training.png)

**Macro-F1 latih / validasi per epoch**

| Run | Epoch 1 | Epoch 2 | Epoch 3 | Epoch 4 | Epoch 5 |
|---|---|---|---|---|---|
| FinBERT + aug | 0,846 / 0,802 | 0,903 / 0,818 | **0,942 / 0,820** | 0,967 / 0,808 | 0,987 / 0,809 |
| FinBERT tanpa aug | 0,814 / 0,783 | 0,873 / 0,815 | **0,910 / 0,820** | 0,931 / 0,815 | 0,958 / 0,813 |
| BERT + aug | 0,848 / 0,803 | 0,906 / 0,817 | **0,945 / 0,821** | 0,972 / 0,816 | 0,988 / 0,815 |
| BERT tanpa aug | 0,822 / 0,791 | 0,871 / 0,816 | **0,913 / 0,820** | 0,937 / 0,813 | 0,963 / 0,816 |

Semua run terbaik di epoch 3. Setelah itu nilai latih terus naik sementara validasi turun, tanda overfitting.

### 🔬 Uji Signifikansi (McNemar, koreksi Holm)

| Model A | Model B | Selisih akurasi | p (Holm) | Signifikan |
|---|---|---|---|---|
| FinBERT aug | BERT aug | -0,11 poin | 1,0 | Tidak |
| FinBERT tanpa aug | BERT tanpa aug | +0,16 poin | 1,0 | Tidak |
| FinBERT aug | FinBERT tanpa aug | -0,06 poin | 1,0 | Tidak |
| BERT aug | BERT tanpa aug | +0,20 poin | 1,0 | Tidak |
| DeBERTa-v3 | DistilBERT | +18,54 poin | < 0,001 | Ya |
| BERT aug | DeBERTa-v3 | +36,73 poin | < 0,001 | Ya |

Model finetuned jauh di atas zero-shot. Di antara model finetuned, domain keuangan (FinBERT) maupun augmentasi tidak memberi perbedaan yang signifikan.

---

## 🎯 Performa per Kelas

Model yang dipakai aplikasi. Format tiap sel: **precision / recall / F1**. Recall sama dengan akurasi pada kelas tersebut.

| Kelas | BERT | FinBERT | DeBERTa-v3 | DistilBERT |
|---|---|---|---|---|
| Bank account and transfer | 0,75 / 0,86 / **0,80** | 0,74 / 0,86 / 0,80 | 0,33 / 0,68 / 0,44 | 0,29 / 0,36 / 0,32 |
| Credit card | 0,80 / 0,79 / **0,80** | 0,80 / 0,79 / 0,79 | 0,27 / 0,87 / 0,41 | 0,21 / 0,35 / 0,26 |
| Credit reporting | 0,77 / 0,79 / **0,78** | 0,74 / 0,82 / 0,78 | 0,60 / 0,52 / 0,56 | 0,31 / 0,43 / 0,36 |
| Debt collection and management | 0,73 / 0,70 / **0,71** | 0,73 / 0,69 / 0,71 | 0,42 / 0,43 / 0,42 | 0,20 / 0,22 / 0,21 |
| Mortgage | 0,92 / 0,94 / 0,93 | 0,93 / 0,92 / **0,93** | 0,88 / 0,72 / 0,79 | 0,30 / 0,37 / 0,33 |
| Payday and personal loan | 0,77 / 0,80 / **0,78** | 0,81 / 0,76 / 0,78 | 0,50 / 0,01 / 0,01 | 0,17 / 0,15 / 0,16 |
| Prepaid card | 0,89 / 0,82 / **0,86** | 0,89 / 0,82 / 0,85 | 0,70 / 0,04 / 0,08 | 0,33 / 0,22 / 0,26 |
| Student loan | 0,94 / 0,94 / **0,94** | 0,94 / 0,93 / 0,94 | 0,93 / 0,61 / 0,74 | 0,61 / 0,20 / 0,30 |
| Vehicle loan or lease | 0,89 / 0,82 / 0,86 | 0,89 / 0,85 / **0,87** | 0,90 / 0,29 / 0,43 | 0,38 / 0,18 / 0,25 |

- **Kelas termudah**: Student loan dan Mortgage.
- **Kelas tersulit**: Debt collection and management.

---

## 🔍 Analisis Kesalahan

### Confusion Matrix

![Confusion matrix enam model](docs/confusion_matrix.png)

### BERT (terbaik): 1.623 kesalahan (17,2%)

| Label asli | Diprediksi | Jumlah | Porsi dari kesalahan kelas itu |
|---|---|---|---|
| Prepaid card | Bank account and transfer | 142 | 76,8% |
| Debt collection and management | Credit reporting | 103 | 32,3% |
| Vehicle loan or lease | Payday and personal loan | 75 | 40,3% |
| Credit reporting | Debt collection and management | 74 | 34,3% |
| Bank account and transfer | Prepaid card | 62 | 41,6% |
| Payday and personal loan | Debt collection and management | 59 | 27,6% |

### FinBERT: 1.633 kesalahan (17,3%)

| Label asli | Diprediksi | Jumlah | Porsi dari kesalahan kelas itu |
|---|---|---|---|
| Prepaid card | Bank account and transfer | 155 | 80,7% |
| Debt collection and management | Credit reporting | 129 | 40,2% |
| Payday and personal loan | Debt collection and management | 75 | 29,5% |
| Bank account and transfer | Prepaid card | 62 | 42,2% |

BERT dan FinBERT sama-sama salah pada 1.356 teks, sebagian besar dari kesalahan masing-masing. Ini menunjukkan kesulitan yang berasal dari teksnya atau batas antar kategori, bukan dari pilihan modelnya.

### DeBERTa-v3: 5.094 kesalahan (53,9%)

- Prepaid card → Credit card: 804 teks (80,1% kesalahan kelas itu).
- Payday and personal loan → Bank account and transfer: 467 teks. Hanya 10 teks yang pernah ditebak sebagai Payday.
- Terlalu sering menebak Credit card (3.332 prediksi dari 9.450, padahal seharusnya 1.050).

### DistilBERT: 6.846 kesalahan (72,4%)

Kesalahan tersebar di semua kelas. Yang terbanyak Prepaid card → Credit card (266) dan Debt collection → Credit reporting (257).

### ⚖️ Kekuatan dan Kelemahan

| Model | ✅ Kekuatan | ⚠️ Kelemahan | 💡 Cocok untuk |
|---|---|---|---|
| **BERT** | Akurasi tertinggi, cepat di GPU | Butuh data berlabel, overfitting | Kategori tetap, akurasi diutamakan |
| **FinBERT** | Setara BERT | Domain keuangan tidak memberi keunggulan di sini | Alternatif BERT |
| **DeBERTa-v3** | Tanpa training, bisa kategori baru | Lambat, hampir gagal di Payday dan Prepaid | Purwarupa dan kategori yang sering berubah |
| **DistilBERT** | Ringan, tanpa training | Akurasi rendah (27,6%) | Pembanding dasar |

---

## 🎨 Fitur Utama

### 📝 Klasifikasi Teks
- Satu teks diklasifikasikan oleh empat model sekaligus.
- Menampilkan label, confidence, dan waktu proses.

### 🔦 Penjelasan Pengaruh Kata
- Metode oklusi: satu kata dibuang, lalu diukur seberapa turun peluang kategori yang dipilih.
- Kata yang paling berpengaruh disorot pada teks (maksimum 200 kata).

### ➕ Uji Kategori Baru
- Tambahkan kategori sendiri dan uji langsung dengan model zero-shot.
- Model finetuned tidak berlaku untuk kategori baru.

---

## 🚀 Instalasi

### Database
Aplikasi ini **tidak memakai database**, jadi tidak ada yang perlu dipasang atau dimigrasi. Teks yang dikirim hanya diproses di memori dan tidak disimpan.

### Prasyarat
- Windows dengan PowerShell
- Python 3.11
- PHP 8.x (mis. dari Laragon atau XAMPP)
- Ruang disk sekitar 1,5 GB untuk bobot keempat model

### Langkah 1: Clone repositori
```powershell
git clone https://github.com/dikameo/TEXT-ZERO-SHOT-FINANCE.git
cd TEXT-ZERO-SHOT-FINANCE
```

### Langkah 2: Pasang dependensi
```powershell
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

### Langkah 3: Siapkan bobot model
Bobot FinBERT dan BERT tidak ikut repo. Jalankan notebook 09 atau ambil `finbert_aug.pt` dan `bert_aug.pt` hasil training, lalu ubah ke format folder:

```powershell
python ml/konversi_pt.py "C:\folder\berisi\pt"
```

Hasilnya `ml/models/finbert_aug/` dan `ml/models/bert_aug/`. DeBERTa-v3 dan DistilBERT diunduh otomatis dari Hugging Face jika dijalankan pertama kali dengan:

```powershell
$env:BOLEH_UNDUH = "1"
```

---

## 💻 Penggunaan

### Menjalankan secara lokal
Sesuaikan variabel `$python` dan `$php` di `run.ps1` dengan lokasi di komputer Anda, lalu:

```powershell
.\run.ps1
```

Tunggu sampai muncul `Layanan model siap`, lalu buka http://localhost:8000. Tekan Ctrl+C untuk berhenti.

### Memakai aplikasi
1. Tulis atau pilih contoh keluhan (bahasa Inggris).
2. Jalankan klasifikasi dan bandingkan hasil empat model.
3. Lihat sorotan kata yang memengaruhi prediksi.
4. Jika perlu, tambahkan kategori baru untuk model zero-shot.

### Contoh pemanggilan API
```powershell
$body = @{ aksi = "prediksi"; model = "bert"; text = "The bank charged me an overdraft fee twice." } | ConvertTo-Json
Invoke-RestMethod http://localhost:8000/api.php -Method Post -ContentType "application/json" -Body $body
```

Nilai `model`: `deberta`, `distilbert`, `finbert`, atau `bert`. Hasilnya berisi `label`, `confidence`, dan `detik`.

### Alur aplikasi

```mermaid
flowchart LR
    U["Pengguna"] -->|teks keluhan| V["Web Vue<br/>public/"]
    V -->|POST JSON| P["api.php"]
    P -->|port 8001| S["ml/server.py"]
    S --> Z["Zero-shot<br/>DeBERTa-v3, DistilBERT"]
    S --> F["Finetuned<br/>FinBERT, BERT"]
    Z --> R["Label, confidence, waktu"]
    F --> R
    R --> V
    V -->|minta penjelasan| O["Oklusi: pengaruh tiap kata"]
```

---

## 🌐 Live Demo

### 🎉 Coba sekarang
**[https://uap-ml.dikameo.my.id/](https://uap-ml.dikameo.my.id/)**

Cara deploy tampilan ke GitHub Pages dan backend ke Hugging Face Space ada di [DEPLOY.md](DEPLOY.md).

---

## 📁 Struktur Proyek

```
TEXT-ZERO-SHOT-FINANCE/
│
├── public/                  # Tampilan web
│   ├── index.html
│   ├── app.js               # Logika Vue
│   ├── style.css
│   ├── config.js            # URL API
│   └── api.php              # Perantara ke layanan model
│
├── ml/
│   ├── server.py            # Layanan model (port 8001)
│   ├── konversi_pt.py       # Ubah bobot .pt ke folder model
│   └── models/              # Bobot model (tidak ikut repo)
│
├── notebook/                # 00-13: unduh data, preprocessing, training, evaluasi
├── space/                   # Backend untuk Hugging Face Space
├── dataset/                 # Dokumentasi dataset
├── docs/                    # Grafik EDA dan evaluasi
│
├── run.ps1                  # Menjalankan aplikasi lokal
├── requirements.txt
├── DEPLOY.md
├── keterbatasan.md
└── README.md
```

---

## 🛠️ Teknologi

| Bagian | Teknologi |
|---|---|
| Model | PyTorch, Hugging Face Transformers |
| Backend | Python (`http.server`), PHP |
| Frontend | Vue 3 (CDN), HTML, CSS |
| Data dan evaluasi | pandas, NumPy, scikit-learn, SciPy, Matplotlib (di notebook) |
| Training | Kaggle (2 x Tesla T4) |
| Deploy | GitHub Pages, Hugging Face Spaces |

---

## 📈 Pengembangan Lanjutan

### ⚠️ Keterbatasan saat ini
- Data diseimbangkan. Pada data mentah, Credit reporting sekitar 89%, jadi akurasi ini tidak langsung berlaku untuk proporsi asli.
- Hanya satu seed; selisih kecil bisa berubah pada seed lain.
- Teks dipotong di 256 token.
- Skor tidak bisa dibandingkan langsung dengan penelitian yang memakai 11 kategori.
- Prediksi bisa salah dan bukan nasihat hukum atau keuangan.

Daftar kendala dan hal yang belum teruji ada di [keterbatasan.md](keterbatasan.md).

### 🔮 Rencana
1. Mengurangi overfitting (dropout lebih tinggi, pembekuan sebagian lapisan).
2. Mengulang eksperimen dengan beberapa seed.
3. Menangani teks panjang dengan pemotongan bertahap (chunking).
4. Menguji model pada proporsi kelas asli.
5. Mencoba deskripsi label lain untuk zero-shot.

---

## 📚 Referensi

### Dataset
- Consumer Financial Protection Bureau. *Consumer Complaint Database*. [Tautan](https://www.consumerfinance.gov/data-research/consumer-complaints/)

### Model dan metode
- Devlin, J., dkk. (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*. NAACL.
- Araci, D. (2019). *FinBERT: Financial Sentiment Analysis with Pre-trained Language Models*. arXiv:1908.10063.
- He, P., Gao, J., & Chen, W. (2023). *DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing*. ICLR.
- Sanh, V., dkk. (2019). *DistilBERT, a distilled version of BERT*. arXiv:1910.01108.
- Yin, W., Hay, J., & Roth, D. (2019). *Benchmarking Zero-shot Text Classification*. EMNLP.

---

## 👥 Kontributor

### Tim Proyek
- **[Dikameo](https://github.com/dikameo)**: pelatihan model, aplikasi web, dokumentasi

### Pembimbing
- _[isi nama dosen atau asisten praktikum]_

---

## 🙏 Ucapan Terima Kasih
- **CFPB** atas data keluhan yang terbuka
- **Hugging Face** dan pembuat checkpoint yang dipakai
- **Kaggle** atas GPU untuk training

---

## 📞 Tautan
- **Live Demo**: [uap-ml.dikameo.my.id](https://uap-ml.dikameo.my.id/)
- **Repositori**: [GitHub](https://github.com/dikameo/TEXT-ZERO-SHOT-FINANCE)
- **Dataset**: [CFPB](https://www.consumerfinance.gov/data-research/consumer-complaints/)

---

<div align="center">

**Proyek UAP Praktikum Machine Learning, Semester 7**

</div>

---

## 📊 Ringkasan Angka

<div align="center">

| Metrik | Nilai |
|---|---|
| 🎯 Akurasi terbaik | 82,8% (BERT + augmentasi) |
| 🏆 F1 macro terbaik | 0,828 (BERT + augmentasi) |
| 📦 Model dibandingkan | 4 (6 konfigurasi) |
| 🏷️ Kategori | 9 |
| 📄 Total teks | 63.000 |
| 🧪 Teks uji | 9.450 |

</div>
