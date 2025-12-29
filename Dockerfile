# Gunakan Python 3.10
FROM python:3.10-slim

# 1. Install System Dependencies (sebagai Root)
RUN apt-get update && apt-get install -y \
    build-essential \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# 2. Buat User Khusus 'user' (UID 1000) sesuai standar Hugging Face
RUN useradd -m -u 1000 user

# 3. Set Environment Variables
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# 4. Pindah ke User biasa (bukan Root)
USER user
WORKDIR $HOME/app

# 5. Copy & Install Requirements
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 6. Copy Seluruh Kode Project
# PENTING: --chown=user agar file ini jadi milik user, bukan root
COPY --chown=user . .

# 7. Expose Port
EXPOSE 7860

# 8. Jalankan Aplikasi
CMD ["python", "app/main.py"]