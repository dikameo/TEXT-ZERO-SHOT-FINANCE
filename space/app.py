"""Space Hugging Face (SDK Gradio): API JSON untuk tampilan di github.io + halaman Gradio sederhana."""
import os
import threading

# Di Space modelnya diunduh dari Hugging Face. Atur MODEL_REPO di Settings > Variables.
os.environ.setdefault("BOLEH_UNDUH", "1")
os.environ.setdefault("MODEL_REPO", "dikameo/uap-cfpb-bobot")

import gradio as gr
import uvicorn
from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import modelsvc as M

# Isi dengan alamat github.io, mis. https://dikameo.github.io. Default "*" agar mudah dicoba.
ASAL = [a.strip() for a in os.environ.get("CORS_ORIGIN", "*").split(",")]

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=ASAL, allow_methods=["POST", "OPTIONS"], allow_headers=["Content-Type"])


@app.post("/api")
async def api(req: Request):
    try:
        d = await req.json()
        if not isinstance(d, dict):
            raise ValueError
    except Exception:
        return JSONResponse({"error": "Permintaan tidak valid."}, status_code=400)
    kode, isi = await run_in_threadpool(M.proses, d)
    return JSONResponse(isi, status_code=kode)


def uji(teks, tambahan):
    extra = [c.strip() for c in tambahan.split(",") if c.strip()]
    baris = []
    for m in ("deberta", "distilbert", "finbert", "bert"):
        kode, isi = M.proses({"aksi": "prediksi", "model": m, "text": teks, "tambahan": extra})
        baris.append([m, isi.get("label", isi.get("error")), round(isi.get("confidence", 0), 3)])
    return baris


demo = gr.Interface(
    uji, [gr.Textbox(label="Teks keluhan", lines=6), gr.Textbox(label="Kategori tambahan (pisah koma, opsional)")],
    gr.Dataframe(headers=["model", "kategori", "keyakinan"], label="Hasil"),
    title="Klasifikasi keluhan konsumen keuangan", flagging_mode="never")
app = gr.mount_gradio_app(app, demo, path="/")


def panaskan():
    for m in ("finbert", "bert", "distilbert", "deberta"):
        try:
            M.muat(m)
            print("siap:", m, flush=True)
        except Exception as e:
            print("gagal memuat", m, repr(e), flush=True)


threading.Thread(target=panaskan, daemon=True).start()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860)
