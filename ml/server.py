"""Layanan model (hanya localhost). Dipanggil oleh public/api.php.

POST {"aksi": "prediksi"|"jelaskan", "model": "...", "text": "...", "tambahan": [...]}
"""
import json
import os
import re
import sys
import threading
import time
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# pyarrow tidak dipakai di sini, tetapi ikut terimpor lewat sklearn. Bila DLL-nya diblokir
# Windows (Application Control), anggap tidak terpasang supaya layanan tetap bisa jalan.
try:
    import pyarrow  # noqa: F401
except ImportError:
    sys.modules["pyarrow"] = None

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODELS = Path(__file__).parent / "models"
MAX_LEN = 256
MAX_KATA = 200  # kira-kira isi 256 token; kata setelahnya tidak dilihat model
TEMPLATE = "This consumer complaint is about {}."
# 9 kelas (hasil penggabungan), deskripsi sama dengan notebook 11
DESC = {"Bank account and transfer": "a bank account or a money transfer", "Credit card": "a credit card",
        "Credit reporting": "a credit report or credit score",
        "Debt collection and management": "debt collection or debt relief services",
        "Mortgage": "a mortgage or home loan", "Payday and personal loan": "a payday loan or personal loan",
        "Prepaid card": "a prepaid card or gift card", "Student loan": "a student loan",
        "Vehicle loan or lease": "a car loan or vehicle lease"}
LATIH = {"finbert": "finbert_aug", "bert": "bert_aug"}  # ganti "_aug" jadi "_noaug" untuk versi tanpa augmentasi
ZERO_SHOT = {"deberta": "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli",
             "distilbert": "typeform/distilbert-base-uncased-mnli"}
# Hanya untuk deploy: unduh model dari Hugging Face. Lokal tetap offline.
BOLEH_UNDUH = os.environ.get("BOLEH_UNDUH") == "1"
MODEL_REPO = os.environ.get("MODEL_REPO")  # repo berisi folder finbert_aug/ dan bert_aug/
KUNCI = threading.Lock()  # satu inferensi dalam satu waktu (CPU)


def clean(t):
    # sama dengan pembersihan saat training
    t = re.sub(r"\b[Xx]{2,}([/-][Xx0-9]+)*\b", " ", t)
    return " ".join(t.split())


@lru_cache(maxsize=None)
def muat(nama):
    if nama in LATIH:
        sumber = MODELS / LATIH[nama]
        if not sumber.exists() and MODEL_REPO:
            from huggingface_hub import snapshot_download
            snapshot_download(MODEL_REPO, local_dir=MODELS, allow_patterns=[f"{LATIH[nama]}/*"],
                              token=os.environ.get("HF_TOKEN"))
    else:
        lokal = MODELS / nama
        sumber = lokal if lokal.exists() else ZERO_SHOT[nama]
    # local_files_only: lokal tidak pernah mengunduh diam-diam
    tok = AutoTokenizer.from_pretrained(sumber, local_files_only=not BOLEH_UNDUH)
    model = AutoModelForSequenceClassification.from_pretrained(sumber, local_files_only=not BOLEH_UNDUH).float().eval()  # float16 sangat lambat di CPU
    return tok, model


def logits(nama, teks, pasangan=None):
    tok, model = muat(nama)
    out = []
    for i in range(0, len(teks), 16):
        enc = tok(teks[i:i + 16], pasangan[i:i + 16] if pasangan else None, truncation=True if not pasangan else "only_first",
                  max_length=MAX_LEN, padding=True, return_tensors="pt")
        with torch.no_grad():
            out.append(model(**enc).logits)
    return torch.cat(out)


def indeks_nli(nama):
    l2i = {k.lower(): v for k, v in muat(nama)[1].config.label2id.items()}
    return l2i["entailment"], l2i.get("contradiction", l2i.get("neutral"))


def prediksi(nama, teks, tambahan):
    teks = clean(teks)
    if nama in LATIH:
        probs = logits(nama, [teks]).softmax(1)[0]
        labels = [muat(nama)[1].config.id2label[i] for i in range(len(probs))]
    else:
        kelas = {**DESC, **{c: c.lower() for c in tambahan if c not in DESC}}
        labels = list(kelas)
        ent, _ = indeks_nli(nama)
        hipotesis = [TEMPLATE.format(d) for d in kelas.values()]
        probs = logits(nama, [teks] * len(labels), hipotesis)[:, ent].softmax(0)
    i = int(probs.argmax())
    return {"label": labels[i], "confidence": float(probs[i])}


def jelaskan(nama, teks, label):
    """Pengaruh kata (oklusi): seberapa turun peluang label bila kata itu dibuang."""
    kata = teks.split()
    n = min(len(kata), MAX_KATA)
    varian = [clean(" ".join(kata))] + [clean(" ".join(kata[:i] + kata[i + 1:])) for i in range(n)]
    if nama in LATIH:
        idx = muat(nama)[1].config.label2id[label]
        p = logits(nama, varian).softmax(1)[:, idx]
    else:
        ent, con = indeks_nli(nama)
        hipotesis = [TEMPLATE.format(DESC.get(label, label.lower()))] * len(varian)
        p = logits(nama, varian, hipotesis)[:, [ent, con]].softmax(1)[:, 0]
    turun = [max(0.0, float(p[0] - x)) for x in p[1:]]
    puncak = max(turun, default=0) or 1.0
    skor = [t / puncak for t in turun] + [0.0] * (len(kata) - n)
    return {"kata": [{"teks": k, "skor": s} for k, s in zip(kata, skor)]}


def proses(d):
    """Satu permintaan JSON -> (kode HTTP, isi). Dipakai Handler lokal dan app.py di Space."""
    try:
        nama, teks = d["model"], str(d["text"]).strip()
        if nama not in (*LATIH, *ZERO_SHOT) or not clean(teks) or len(teks) > 5000:
            return 400, {"error": "Teks kosong, terlalu panjang, atau model tidak dikenal."}
        with KUNCI:
            try:
                muat(nama)
            except OSError:
                return 503, {"error": "Model belum diunduh."}
            mulai = time.time()
            if d.get("aksi") == "jelaskan":
                hasil = jelaskan(nama, teks, str(d["label"]))
            else:
                hasil = prediksi(nama, teks, [str(c)[:60] for c in d.get("tambahan", [])][:10])
            hasil["detik"] = time.time() - mulai
        return 200, hasil
    except Exception as e:
        print("proses gagal:", repr(e), flush=True)
        return 500, {"error": "Model gagal memproses teks."}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        except Exception:
            return self.kirim(400, {"error": "Permintaan tidak valid."})
        self.kirim(*proses(d))

    def kirim(self, kode, isi):
        data = json.dumps(isi).encode()
        self.send_response(kode)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    for nama in ("finbert", "bert", "distilbert", "deberta"):
        print(f"Memuat {nama}...", flush=True)
        try:
            muat(nama)
        except Exception as e:  # model yang gagal dimuat dilaporkan per permintaan
            print(f"  {nama} gagal: {e!r}", flush=True)
    print("Layanan model siap di http://127.0.0.1:8001", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
