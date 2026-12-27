FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends php-cli && rm -rf /var/lib/apt/lists/*

# Hugging Face Spaces menjalankan container sebagai user 1000
RUN useradd -m -u 1000 app
USER app
WORKDIR /home/app/uap
ENV HOME=/home/app PATH=/home/app/.local/bin:$PATH PYTHONUNBUFFERED=1

COPY --chown=app requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r requirements.txt

COPY --chown=app ml/server.py ml/server.py
COPY --chown=app public public
COPY --chown=app start.sh .

# Dua model zero-shot diunduh dari Hugging Face; FinBERT dan BERT dari MODEL_REPO (lihat DEPLOY.md)
ENV BOLEH_UNDUH=1 PHP_CLI_SERVER_WORKERS=4
EXPOSE 7860
CMD ["sh", "start.sh"]
