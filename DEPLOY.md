# Deploy: github.io (tampilan) + Hugging Face Space Gradio (model)

```
github.io  --fetch-->  HF Space (Gradio/FastAPI, CORS)  -->  repo model HF (bobot)
 tampilan Vue          menjalankan 4 model                   finbert_aug, bert_aug
```

Ganti `NAMA-KAMU` dengan username Hugging Face. Perintah dijalankan di PowerShell. Kendala yang diketahui ada di [keterbatasan.md](keterbatasan.md).

## 1. Unggah bobot FinBERT dan BERT (9 kelas) ke repo model

Buat token **Write** di https://huggingface.co/settings/tokens. Jangan bagikan ke siapa pun.

```powershell
cd "d:\SEMESTER 7\PRAKTIKUM\UAP"
$hf = "$env:LOCALAPPDATA\Programs\Python\Python311\Scripts\hf.exe"
& $hf auth login
& $hf repos create NAMA-KAMU/uap-cfpb-bobot --type model --private
& $hf upload NAMA-KAMU/uap-cfpb-bobot ml/models/finbert_aug finbert_aug
& $hf upload NAMA-KAMU/uap-cfpb-bobot ml/models/bert_aug bert_aug
```

## 2. Space backend (SDK Gradio)

Pakai Space yang sudah ada (`ZERO-SHOT-FINANCE`, ubah SDK lewat README) atau buat baru dengan SDK **Gradio**, hardware **CPU basic**.
Di **Settings > Variables and secrets**:
- Variable `MODEL_REPO` = `NAMA-KAMU/uap-cfpb-bobot`
- Secret `HF_TOKEN` = token **Read** (wajib bila repo model private)
- Variable `CORS_ORIGIN` = `https://NAMA-KAMU-GITHUB.github.io` (setelah alamat Pages diketahui)

Isi Space ada di folder `space/` repo ini (`app.py`, `modelsvc.py`, `requirements.txt`, `README.md`). Salin ke clone Space, lalu:

```powershell
git clone https://huggingface.co/spaces/NAMA-KAMU/NAMA-SPACE
# salin isi space/ ke folder itu
cd NAMA-SPACE; git add .; git commit -m "Backend Gradio"; git push
```

Tab **Logs** menampilkan "siap: finbert", dst. Start pertama mengunduh sekitar 1,4 GB.

## 3. Tampilan di GitHub Pages

1. Repo GitHub: **Settings > Pages > Source: GitHub Actions**.
2. **Settings > Secrets and variables > Actions > Variables**: `SPACE_URL` = `https://NAMA-KAMU-NAMA-SPACE.hf.space` (tanpa garis miring akhir).
3. Push ke `main`; workflow `.github/workflows/pages.yml` menerbitkan folder `public/`.

Alamat: `https://NAMA-KAMU-GITHUB.github.io/TEXT-ZERO-SHOT-FINANCE/`

## Jalan lokal

`run.ps1` menjalankan `ml/server.py` dan `php -S`. `ml/server.py` memuat `finbert_aug` dan `bert_aug` dari `ml/models/`.
