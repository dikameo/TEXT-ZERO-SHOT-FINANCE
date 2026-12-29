# Keterbatasan dan hal yang belum teruji

Dicatat per 29 Des 2026. Keterbatasan model dan data ada di [README](README.md#keterbatasan).

## Jalan lokal

- Sudah diuji: keempat model memuat dan memprediksi lewat `api.php`, penjelasan kata, dan uji kategori baru di browser.
- Windows (Application Control) bisa memblokir DLL `pyarrow`. `ml/server.py` mengabaikan `pyarrow` bila gagal diimpor; aplikasi tidak membutuhkannya.
- `run.ps1` memakai lokasi Python dan PHP tertentu; sesuaikan di komputer lain.

## Tampilan

- Tombol "Batalkan" belum diuji.
- Tampilan HP disusun satu kolom, belum disamakan dengan desain dan belum diuji di layar sempit.

## Deploy

- Demo https://uap-ml.dikameo.my.id/ sudah dicek: halaman tampil dan prediksi FinBERT berhasil. Model lain dan penjelasan kata belum dicek di sana.
- Jalur GitHub Pages + Hugging Face Space di `DEPLOY.md` belum diuji. `space/modelsvc.py` adalah salinan `ml/server.py` yang belum memuat penanganan `pyarrow`.
- `CORS_ORIGIN` default `*`, artinya semua domain boleh memanggil API. Batasi bila perlu.

## Notebook

- Angka di README berasal dari berkas hasil training; notebook tidak dijalankan ulang di komputer ini.
