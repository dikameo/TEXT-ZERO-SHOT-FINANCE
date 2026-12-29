# Klasifikasi Keluhan Konsumen Keuangan (CFPB)

Komparasi zero-shot (DeBERTa-v3, DistilBERT) dan finetuned (FinBERT, BERT) untuk mengklasifikasikan teks keluhan keuangan ke dalam 9 kategori.

**Demo langsung:** https://uap-ml.dikameo.my.id/

## Daftar isi

1. [Deskripsi proyek](#1-deskripsi-proyek)
2. [Instalasi dan menjalankan aplikasi](#2-instalasi-dan-menjalankan-aplikasi)
3. [Model](#3-model)
4. [Hasil dan analisis](#4-hasil-dan-analisis)
5. [Deploy](#5-deploy)

## 1. Deskripsi proyek

### Latar belakang

Consumer Financial Protection Bureau (CFPB) menerima jutaan keluhan, dan tiap keluhan perlu masuk ke kategori yang tepat. Model finetuned butuh banyak data berlabel dan harus dilatih ulang saat kategori berubah. Model zero-shot tidak memerlukan itu, tetapi ketepatannya belum tentu setara.

### Tujuan

- Mengukur selisih kinerja model zero-shot dan finetuned pada keluhan keuangan.
- Menguji apakah FinBERT (domain keuangan) lebih baik daripada BERT umum.
- Melihat pengaruh augmentasi teks terhadap hasil.
- Menyediakan aplikasi web untuk mencoba keempat model, lengkap dengan penjelasan pengaruh kata.

### Fitur aplikasi

- Klasifikasi satu teks dengan empat model sekaligus, beserta confidence dan waktu proses.
- Sorotan kata yang paling memengaruhi prediksi.
- Uji kategori baru (khusus model zero-shot).

### Data

- Sumber: [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) dan arsip narasinya, keluhan 27 Desember 2023 sampai 27 Desember 2026. Teks narasi hanya tersedia sampai 11 Agustus 2026.
- Pembersihan: sensor CFPB (`XXXX`) dan spasi berlebih dihapus, teks di bawah 10 kata dibuang, teks templat dan teks berlabel ganda dideduplikasi.
- Kategori yang sering tertukar digabung, sehingga 11 kategori asli menjadi 9.
- 63.000 teks seimbang (7.000 per kategori): 44.100 latih, 9.450 validasi, 9.450 uji (70/15/15).

Penjelasan lengkap dataset, format berkas, cara mendapatkan, dan cara mensitasinya ada di [dataset/README.md](dataset/README.md).

### Taksonomi label

Label berasal dari kolom `Product` pada data CFPB. Sebelas kategori asal diringkas namanya, lalu dua pasang yang sering tertukar (rata-rata minimal 10% pada model sederhana TF-IDF + regresi logistik) digabung, sehingga menjadi 9 kelas.

| No | Kelas (label model) | Nilai `Product` asal di CFPB | Deskripsi untuk zero-shot |
|---|---|---|---|
| 0 | Bank account and transfer | Checking or savings account; Money transfer, virtual currency, or money service | a bank account or a money transfer |
| 1 | Credit card | Credit card | a credit card |
| 2 | Credit reporting | Credit reporting or other personal consumer reports | a credit report or credit score |
| 3 | Debt collection and management | Debt collection; Debt or credit management | debt collection or debt relief services |
| 4 | Mortgage | Mortgage | a mortgage or home loan |
| 5 | Payday and personal loan | Payday loan, title loan, personal loan, or advance loan | a payday loan or personal loan |
| 6 | Prepaid card | Prepaid card | a prepaid card or gift card |
| 7 | Student loan | Student loan | a student loan |
| 8 | Vehicle loan or lease | Vehicle loan or lease | a car loan or vehicle lease |

```mermaid
flowchart LR
    A1["Checking or savings account"] --> K0["Bank account and transfer"]
    A2["Money transfer, virtual currency, or money service"] --> K0
    B1["Debt collection"] --> K3["Debt collection and management"]
    B2["Debt or credit management"] --> K3
    C["7 kategori lainnya"] --> K7["7 kelas tanpa penggabungan"]
```

Penggabungan menaikkan macro-F1 model sederhana tersebut dari 0,740 menjadi 0,786. Kenaikan itu karena soalnya menjadi lebih mudah, bukan karena modelnya lebih baik.

**Dasar penggabungan label**

![Kemiripan kosakata, persentase tertukar, dan dendrogram 11 kategori](docs/label_kemiripan.png)

Di dendrogram, hanya dua pasang yang melewati batas 10%: Bank account + Money transfer (14,0% tertukar) dan Debt collection + Debt or credit management (11,6%). Credit reporting dan Debt collection tertukar 10,2%, tetapi tidak digabung karena yang dibandingkan adalah rata-rata terhadap kelompok Debt collection + Debt or credit management (8,3%).

![Jumlah teks per kelas baru dan confusion matrix model sederhana setelah digabung](docs/label_setelah_gabung.png)

### Eksplorasi data (EDA)

**Sebaran seluruh keluhan** (15,6 juta, 11 kategori asli)

![Jumlah keluhan per kategori, issue, dan perusahaan](docs/eda_semua_keluhan.png)

Data sangat tidak seimbang: Credit reporting mencakup 89,4% keluhan, dan tiga biro kredit (TransUnion, Equifax, Experian) mendominasi daftar perusahaan. Karena itu data model diseimbangkan per kelas. Kolom Issue dan Company tidak dipakai sebagai masukan model karena bisa membocorkan label.

**Ketersediaan teks narasi**

![Keluhan per bulan dan persentase yang memiliki teks](docs/eda_ketersediaan_teks.png)

Hanya sebagian keluhan yang memiliki teks, karena teks terbit bila konsumen mengizinkan. Persentasenya turun tajam sejak akhir 2025 dan habis pada Agustus 2026. Keluhan berteks juga bukan sampel acak: porsi Credit reporting di antaranya 71,8%, dibanding 89,4% pada seluruh keluhan.

**Panjang teks dan sebaran waktu** (data model)

![Jumlah kata per kelas dan sebaran waktu](docs/eda_panjang_dan_waktu.png)

Median panjang teks 119 kata (Credit reporting) sampai 213 kata (Mortgage). Sekitar 38,9% teks diperkirakan melewati batas 256 token sehingga terpotong, paling banyak pada Mortgage (53,6%). Data didominasi tahun 2024 dan 2025.

**Kata khas tiap kelas** (angka: persentase keluhan di kelas itu yang memuat kata tersebut)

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

### Pipeline

**Pipeline data, training, dan evaluasi**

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

**Alur aplikasi saat dipakai**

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

## 2. Instalasi dan menjalankan aplikasi

### Database

Aplikasi ini **tidak memakai database**, jadi tidak ada yang perlu dipasang atau dimigrasi. Teks yang dikirim hanya diproses di memori dan tidak disimpan. Yang perlu disiapkan adalah berkas bobot model.

### Kebutuhan

- Python 3.11
- PHP 8.x (mis. dari Laragon atau XAMPP)
- Ruang disk sekitar 1,5 GB untuk bobot keempat model

### Instalasi (Windows, PowerShell)

```powershell
git clone https://github.com/dikameo/TEXT-ZERO-SHOT-FINANCE.git
cd TEXT-ZERO-SHOT-FINANCE
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

### Menyiapkan bobot model

Bobot FinBERT dan BERT tidak ikut repo. Jalankan notebook 09 atau ambil `finbert_aug.pt` dan `bert_aug.pt` hasil training, lalu ubah ke format folder:

```powershell
python ml/konversi_pt.py "C:\folder\berisi\pt"
```

Hasilnya `ml/models/finbert_aug/` dan `ml/models/bert_aug/`.

DeBERTa dan DistilBERT diunduh otomatis dari Hugging Face jika dijalankan pertama kali dengan:

```powershell
$env:BOLEH_UNDUH = "1"
```

### Menjalankan

Sesuaikan variabel `$python` dan `$php` di `run.ps1` dengan lokasi di komputer Anda, lalu:

```powershell
.\run.ps1
```

Tunggu sampai muncul `Layanan model siap`, lalu buka http://localhost:8000. Tekan Ctrl+C untuk berhenti.

### Struktur folder

| Folder/berkas | Isi |
|---|---|
| `public/` | Tampilan web (Vue) dan `api.php` |
| `ml/server.py` | Layanan model Python (port 8001) |
| `space/` | Backend untuk Hugging Face Space |
| `notebook/` | Notebook 01-13: unduh data, preprocessing, training, evaluasi |
| `docs/` | Grafik evaluasi |

## 3. Model

| Model | Basis | Metode |
|---|---|---|
| DeBERTa-v3 | `MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli` | Zero-shot (NLI) |
| DistilBERT | `typeform/distilbert-base-uncased-mnli` | Zero-shot (NLI) |
| FinBERT | `ProsusAI/finbert` | Finetuned |
| BERT | `bert-base-uncased` | Finetuned |

**Zero-shot.** Model tidak dilatih pada data keluhan. Untuk tiap teks, model menilai 9 hipotesis berbentuk *"This consumer complaint is about {kategori}."* dan memilih yang skor *entailment*-nya tertinggi.

**Finetuning.** Learning rate 2e-5, weight decay 0,01, warmup 0,36 epoch, panjang maksimum 256 token, seed 42, early stopping (patience 2) berdasarkan macro-F1 validasi. Tiap model dilatih dua kali: dengan dan tanpa augmentasi.

**Augmentasi.** 30% data latih diberi penghapusan kata acak (peluang 10%) dan penukaran kata bersebelahan, lalu ditambahkan ke data asli. Aplikasi memakai versi augmentasi.

**Penjelasan.** Pengaruh kata dihitung dengan oklusi: satu kata dibuang, lalu diukur seberapa turun peluang kategori yang dipilih.

## 4. Hasil dan analisis

### Perbandingan pada data uji (9.450 teks)

| Model | Akurasi | Precision | Recall | F1 macro | ms/teks* |
|---|---|---|---|---|---|
| BERT + augmentasi | **0,828** | 0,830 | 0,828 | **0,828** | 3,0 |
| FinBERT tanpa augmentasi | 0,828 | 0,830 | 0,828 | 0,828 | 3,0 |
| FinBERT + augmentasi | 0,827 | 0,830 | 0,827 | 0,828 | 3,0 |
| BERT tanpa augmentasi | 0,826 | 0,828 | 0,826 | 0,826 | 3,0 |
| DeBERTa-v3 zero-shot | 0,461 | 0,613 | 0,461 | 0,432 | 50,9 |
| DistilBERT zero-shot | 0,276 | 0,310 | 0,276 | 0,272 | 14,7 |

\* Diukur di satu GPU dengan batch 64. Di CPU jauh lebih lambat.

### F1 per kategori (model yang dipakai aplikasi)

| Kategori | BERT | FinBERT | DeBERTa-v3 | DistilBERT |
|---|---|---|---|---|
| Bank account and transfer | 0,802 | 0,798 | 0,440 | 0,320 |
| Credit card | 0,797 | 0,793 | 0,414 | 0,260 |
| Credit reporting | 0,780 | 0,780 | 0,557 | 0,360 |
| Debt collection and management | 0,713 | 0,713 | 0,421 | 0,210 |
| Mortgage | 0,927 | 0,929 | 0,790 | 0,333 |
| Payday and personal loan | 0,784 | 0,782 | 0,009 | 0,158 |
| Prepaid card | 0,857 | 0,851 | 0,082 | 0,259 |
| Student loan | 0,940 | 0,937 | 0,736 | 0,301 |
| Vehicle loan or lease | 0,857 | 0,866 | 0,434 | 0,247 |

### Confusion matrix

![Confusion matrix enam model](docs/confusion_matrix.png)

### Kurva training

![Kurva macro-F1 dan cross-entropy](docs/kurva_training.png)

### Analisis

- **Finetuned jauh di atas zero-shot.** Selisih akurasi BERT dan DeBERTa-v3 sekitar 37 poin, signifikan menurut uji McNemar.
- **FinBERT tidak lebih unggul dari BERT.** Selisih antar model finetuned di bawah 0,3 poin dan tidak signifikan (McNemar, koreksi Holm, p = 1,0).
- **Augmentasi tidak memberi perbaikan yang signifikan**, dan memperlebar jarak latih-validasi.
- **Overfitting.** Macro-F1 latih versi augmentasi sekitar 0,94, sedangkan validasi 0,82. Versi tanpa augmentasi sekitar 0,91 (status waspada). Semua run terbaik di epoch 3 lalu validation loss naik.
- **Kategori mudah:** Student loan dan Mortgage. **Tersulit:** Debt collection, sering tertukar dengan Credit reporting. Prepaid card sekitar 14% tertebak sebagai Bank account.
- **Kelemahan zero-shot:** DeBERTa-v3 hampir tidak mengenali Payday and personal loan (sering ditebak Bank account) dan Prepaid card (sering ditebak Credit card). Namun ia bisa dipakai untuk kategori baru tanpa pelatihan ulang.

### Keterbatasan

- Data diseimbangkan. Pada data mentah, Credit reporting sekitar 89%, jadi akurasi ini tidak langsung berlaku untuk proporsi asli.
- Hanya satu seed; selisih kecil bisa berubah pada seed lain.
- Teks dipotong di 256 token.
- Skor tidak bisa dibandingkan langsung dengan penelitian yang memakai 11 kategori.
- Prediksi bisa salah dan bukan nasihat hukum atau keuangan.

## 5. Deploy

Aplikasi yang berjalan: https://uap-ml.dikameo.my.id/

Cara deploy tampilan ke GitHub Pages dan backend ke Hugging Face Space ada di [DEPLOY.md](DEPLOY.md). Kendala dan hal yang belum teruji ada di [keterbatasan.md](keterbatasan.md).
