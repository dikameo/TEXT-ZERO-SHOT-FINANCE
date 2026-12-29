"""Ubah bobot .pt hasil notebook 09 menjadi folder model yang dibaca server.py.

Pakai: python ml/konversi_pt.py <folder berisi bert_aug.pt dan finbert_aug.pt> [folder keluaran]
"""
import json
import sys
from pathlib import Path

try:
    import pyarrow  # noqa: F401  (lihat catatan di server.py)
except ImportError:
    sys.modules["pyarrow"] = None

import torch
from transformers import AutoConfig, AutoTokenizer

asal = Path(sys.argv[1])
tujuan = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "models"
for nama in ("finbert_aug", "bert_aug"):
    ck = torch.load(asal / f"{nama}.pt", map_location="cpu", weights_only=True)
    cfg = json.loads(ck["config"])
    cfg = AutoConfig.for_model(cfg.pop("model_type"), **{k: v for k, v in cfg.items() if k not in ("dtype", "torch_dtype")})
    cfg.id2label = dict(enumerate(ck["labels"]))
    cfg.label2id = {v: k for k, v in cfg.id2label.items()}
    out = tujuan / nama
    AutoTokenizer.from_pretrained(ck["base_model"]).save_pretrained(out)  # perlu internet sekali
    cfg.save_pretrained(out)
    torch.save(ck["state_dict"], out / "pytorch_model.bin")
    print("selesai:", out)
