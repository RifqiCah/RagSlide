# 1. Gunakan Python versi ringan
FROM python:3.10-slim

# 2. Buat user baru (Hugging Face tidak suka jalan sebagai root)
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# 3. Siapkan folder kerja
WORKDIR $HOME/app

# 4. Copy file requirements & Install
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy seluruh kode project ke dalam container
COPY --chown=user . .

# 6. Buka permission untuk folder data (PENTING untuk ChromaDB)
# Kita buat folder data/raw_pdfs dan parent_docs biar tidak error permission
RUN mkdir -p data/raw_pdfs parent_docs chroma_db && \
    chmod -R 777 data parent_docs chroma_db

# 7. Jalankan Server FastAPI
# Port 7860 adalah port wajib di Hugging Face Spaces
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]