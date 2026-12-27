# Deploy ke Hugging Face Spaces

Satu Space (Docker) menjalankan PHP dan layanan model Python sekaligus. Perlu akun gratis di huggingface.co dan `git`.

Ganti `NAMA-KAMU` dengan username Hugging Face-mu. Semua perintah dijalankan di PowerShell.

## 1. Unggah bobot FinBERT dan BERT ke repo model (private)

Buat token di https://huggingface.co/settings/tokens (tipe **Write**). Jangan bagikan token ini ke siapa pun.

```powershell
cd "d:\SEMESTER 7\PRAKTIKUM\UAP"
$hf = "$env:LOCALAPPDATA\Programs\Python\Python311\Scripts\hf.exe"
& $hf auth login                                  # tempel token Write di sini
& $hf repos create NAMA-KAMU/uap-cfpb-bobot --type model --private
& $hf upload NAMA-KAMU/uap-cfpb-bobot ml/models/finbert_noaug finbert_noaug
& $hf upload NAMA-KAMU/uap-cfpb-bobot ml/models/bert_noaug bert_noaug
```

## 2. Buat Space

1. https://huggingface.co/new-space, pilih **Docker** (template Blank), hardware **CPU basic (gratis)**, visibility sesuai keinginan.
2. Di Space itu buka **Settings → Variables and secrets**:
   - Secret `HF_TOKEN`: token **Read** baru (jangan pakai token Write).
   - Variable `MODEL_REPO`: `NAMA-KAMU/uap-cfpb-bobot`

## 3. Dorong kode

```powershell
cd "d:\SEMESTER 7\PRAKTIKUM\UAP"
git init -b main
git add .
git commit -m "Deploy"
git remote add space https://huggingface.co/spaces/NAMA-KAMU/NAMA-SPACE
git push space main --force
```

`--force` diperlukan karena Space baru sudah berisi README bawaan. Saat diminta password, tempel token Write.

## 4. Tunggu dan uji

Tab **Logs** di Space menampilkan proses build (beberapa menit) lalu "Layanan model siap". Start pertama mengunduh sekitar 1,4 GB model. Alamat aplikasi: `https://NAMA-KAMU-NAMA-SPACE.hf.space`

## Memperbarui

Ubah file, lalu `git add .`, `git commit -m "..."`, `git push space main`.
