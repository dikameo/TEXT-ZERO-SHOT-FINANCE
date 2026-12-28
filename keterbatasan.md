# Keterbatasan dan hal yang belum selesai

Dicatat per 28 Des 2026. Yang tertulis di sini adalah hal yang tidak bisa saya (Claude) kerjakan atau uji dari komputer ini, bukan hal yang sudah dipastikan salah.

## 1. Tidak ada kode yang pernah dijalankan setelah ganti ke model 9 kelas

- **Smart App Control (SAC) Windows aktif** dan memblokir library native Python (`pyarrow`, `onnx`, `optree`; log Code Integrity event 3033/3077 "did not meet the Enterprise signing level requirements"). Akibatnya `from transformers import ...` gagal di komputer ini.
- Belum teruji: memuat `finbert_aug`/`bert_aug` dari `pytorch_model.bin`, `proses()` di `ml/server.py`, `app.py` (FastAPI + Gradio), dan tampilan yang memakai 9 kelas.
- Yang sudah dicek hanya sintaks Python (`ast.parse`), sintaks JS (`node --check`), dan preflight CORS di `public/api.php` (balasan 204 dengan header yang benar).
- Cara menutup celah: matikan SAC (Windows Security > App & browser control > Smart App Control), atau jalankan di Colab/Kaggle/WSL.

## 2. Hal yang hanya bisa dilakukan pemilik akun

| Langkah | Alasan saya berhenti |
|---|---|
| Unggah bobot ke repo model Hugging Face | Perlu token Write milik Anda; token tidak boleh saya minta lewat chat |
| `git push` ke Space `dikameo/ZERO-SHOT-FINANCE` | Perlu login/token Hugging Face |
| Isi variabel `SPACE_URL` di GitHub, aktifkan Pages (Source: GitHub Actions) | Pengaturan akun/repo Anda |
| Isi `MODEL_REPO`, `HF_TOKEN`, `CORS_ORIGIN` di Settings Space | Pengaturan akun Anda |

## 3. Risiko teknis di Space (belum terbukti)

- Bobot disimpan sebagai `pytorch_model.bin` (format torch), bukan safetensors, karena library safetensors/transformers tidak bisa dimuat di komputer ini. Transformers 5 seharusnya masih memuatnya, tapi belum dicoba.
- `gr.mount_gradio_app` dan argumen `flagging_mode` bergantung versi Gradio. Bila build gagal, baca tab Logs.
- Nama repo model default di `space/app.py` adalah `dikameo/uap-cfpb-bobot`; ubah lewat variabel `MODEL_REPO` bila berbeda.
- Space gratis tertidur saat lama tidak dipakai; permintaan pertama bisa lama atau gagal sampai 4 model selesai dimuat (sekitar 1,4 GB).
- Penjelasan kata (oklusi) menjalankan model puluhan kali per teks; di CPU gratis bisa puluhan detik untuk teks panjang.
- `CORS_ORIGIN` default `*` (semua domain boleh memanggil API). Batasi ke alamat github.io setelah diketahui.
- `space/modelsvc.py` adalah salinan `ml/server.py`; bila salah satu diubah, salin ulang.

## 4. Model dan data

- Dipakai versi **augmentasi** (`*_aug`) untuk FinBERT dan BERT. Itu asumsi saya dari nama `bert_aug.pt`; ganti ke `_noaug` di `LATIH` (`ml/server.py`) bila yang dimaksud lain.
- Aplikasi sekarang **9 kelas** (hasil gabungan, mis. "Bank account and transfer"). Teks di desain Penpot V8 masih menyebut "3 model" dan contoh "Money transfer"/"Crypto scam", jadi tidak sinkron dengan aplikasi.
- Model zero-shot (DeBERTa, DistilBERT) tidak diubah; label mereka mengikuti `DESC` 9 kelas di `ml/server.py`.
- Model 10 kelas lama dipindahkan ke `ml/models/_lama10/` (tidak dihapus, tidak di-git).
- Tidak ada pengujian akurasi ulang; angka akurasi hanya dari `results (1)/hasil/run_*.json`.

## 5. Opsi yang sudah ditinggalkan

- **ONNX + transformers.js (semua di browser):** belum dikonversi karena `onnx` diblokir SAC. Skrip `ml/ekspor_onnx.py` sudah ada tapi belum pernah dijalankan; harus dijalankan di Colab/Kaggle.
- **Docker Space:** bertanda "Paid" di akun Anda. `Dockerfile` dan `start.sh` dihapus dari repo GitHub.
- **Vercel:** tidak mendukung PHP dan batas fungsinya terlalu kecil untuk torch.

## 6. Notebook

- Notebook 01-13 hanya diperiksa statis; belum ada yang dijalankan di Kaggle.
- `notebook/uap-ml (3).ipynb` masih memuat error `DESC` 11 kelas vs `LABELS` 10 kelas (sel 28) dan belum saya perbaiki.
