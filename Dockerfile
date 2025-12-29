# Gunakan Python 3.10 sebagai base image
FROM python:3.10-slim

# Set working directory
WORKDIR /home/user/app

# Update pip
RUN pip install --upgrade pip

# Install dependencies sistem dasar
# Kita tambahkan 'sqlite3' juga biar aman
RUN apt-get update && apt-get install -y \
    build-essential \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python libraries
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh kode
COPY . .

# Buat folder data manual
RUN mkdir -p data/raw_pdfs chroma_db parent_docs

# Beri izin awal (Build time)
RUN chmod -R 777 .

# Expose port
EXPOSE 7860

# --- BAGIAN PENTING (PERUBAHAN DISINI) ---
# Kita gunakan "sh -c" untuk menjalankan 2 perintah sekaligus:
# 1. chmod -R 777 .  -> Buka paksa izin folder (Runtime Fix)
# 2. python app/main.py -> Baru jalankan aplikasi
CMD ["sh", "-c", "chmod -R 777 . && python app/main.py"]