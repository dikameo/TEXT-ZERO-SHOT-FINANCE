# Klasifikasi keluhan konsumen keuangan (CFPB)

Membandingkan DeBERTa-v3 dan DistilBERT (zero-shot) dengan FinBERT dan BERT (finetuned, 9 kelas), lengkap dengan penjelasan pengaruh kata (oklusi).

- `public/` tampilan Vue, diterbitkan ke GitHub Pages
- `space/` backend Hugging Face Space (Gradio/FastAPI) yang menjalankan model
- `ml/server.py` layanan model untuk jalan lokal (`run.ps1`)
- `notebook/` notebook 01-13 (training dan evaluasi)

Cara deploy: [DEPLOY.md](DEPLOY.md). Kendala dan hal yang belum teruji: [keterbatasan.md](keterbatasan.md).
