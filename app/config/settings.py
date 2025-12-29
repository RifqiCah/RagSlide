import os
from dotenv import load_dotenv

load_dotenv()

# --- API KEYS ---
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
LLAMA_CLOUD_API_KEY = os.getenv("LLAMA_CLOUD_API_KEY") # ✅ Sudah benar ditambah ini

# --- LLM CONFIG ---
LLM_MODEL = "deepseek-chat"
LLM_BASE_URL = "https://api.deepseek.com"

# --- PATHS (Disarankan konsisten pakai os.path.join biar aman di Windows/Linux) ---
BASE_DIR = os.getcwd() # Folder project utama

# Path database Vector (Child)
CHROMA_PATH = os.path.join(BASE_DIR, "app", "data", "chroma_db")

# Path database Dokumen Utuh (Parent)
PARENT_DOC_STORE_PATH = os.path.join(BASE_DIR, "app", "data", "parent_docs")

# --- EMBEDDING ---
# Model multilingual ini bagus untuk Indonesia
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# --- SPLITTING CONFIG (PARENT-CHILD) ---
# Parent Chunk: Ukuran besar (misal 1 halaman penuh/2000 char) agar konteks tabel/paragraf tidak putus
PARENT_CHUNK_SIZE = 5000 

# Child Chunk: Ukuran kecil (400 char) agar pencarian vector sangat spesifik & akurat
CHILD_CHUNK_SIZE = 1000 

# Overlap: Agar tidak ada kalimat yang terpotong di perbatasan chunk
CHUNK_OVERLAP = 500

CHROMA_PATH = "/tmp/chroma_db"
PARENT_DOC_STORE_PATH = "/tmp/parent_docs"