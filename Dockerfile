# Gunakan Python 3.10 sebagai base image
FROM python:3.10-slim

# Set working directory di dalam container
WORKDIR /home/user/app

# Update pip ke versi terbaru (opsional, tapi bagus untuk menghindari warning)
RUN pip install --upgrade pip

# Install dependencies sistem PENTING saja (gcc untuk compile library python)
# SAYA HAPUS 'software-properties-common' DAN 'curl' BIAR TIDAK ERROR
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy file requirements dulu
COPY requirements.txt .

# Install Python libraries
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh kodingan ke dalam container
COPY . .

# --- BAGIAN PENTING (SOLUSI READONLY DATABASE) ---
# 1. Buat folder data secara manual
RUN mkdir -p data/raw_pdfs chroma_db parent_docs

# 2. Berikan izin FULL (777) ke SELURUH folder aplikasi
RUN chmod -R 777 .
# -------------------------------------------------

# Expose port 7860
EXPOSE 7860

# Jalankan aplikasi
CMD ["python", "app/main.py"]