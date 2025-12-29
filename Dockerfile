# Gunakan Python 3.10 sebagai base image
FROM python:3.10-slim

# Set working directory di dalam container
WORKDIR /home/user/app

# Install dependencies sistem (gcc, dll) untuk jaga-jaga library Python butuh compile
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/*

# Copy file requirements dulu
COPY requirements.txt .

# Install Python libraries
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh kodingan ke dalam container
COPY . .

# --- BAGIAN PENTING (SOLUSI PERMISSION ERROR) ---
# 1. Buat folder data secara manual biar root yang bikin
RUN mkdir -p data/raw_pdfs chroma_db parent_docs

# 2. Berikan izin FULL (777) ke SELURUH folder aplikasi (.)
# Ini menjamin user manapun (termasuk user Hugging Face) bisa nulis database
RUN chmod -R 777 .
# ---------------------------------------------

# Expose port 7860
EXPOSE 7860

# Jalankan aplikasi
CMD ["python", "app/main.py"]