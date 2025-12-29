import os
import shutil
import sys
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware

# --- SETUP PATH IMPORT ---
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# --- MODULE INTERNAL ---
# (Pastikan module ini ada, kalau error import, cek struktur folder)
try:
    from app.engine.document_loader import load_and_split_pdf
    from app.engine.vector_store import add_documents_to_db
    from app.agent.workflow import app as agent_app
    from app.config.settings import PARENT_DOC_STORE_PATH, CHROMA_PATH 
except ImportError:
    # Fallback untuk testing lokal jika struktur folder beda
    from engine.document_loader import load_and_split_pdf
    from engine.vector_store import add_documents_to_db
    from agent.workflow import app as agent_app
    from config.settings import PARENT_DOC_STORE_PATH, CHROMA_PATH 

# --- 1. INISIALISASI APP (CUKUP SEKALI SAJA!) ---
app = FastAPI(
    title="DeepSeek RAG API",
    description="API Server untuk sistem RAG menggunakan DeepSeek & LangChain",
    version="1.0.0"
)

# --- 2. PASANG CORS DI APP YANG SAMA ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Bintang (*) artinya SEMUA boleh masuk (Aman buat dev)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- SCHEMA DATA (Pydantic) ---
class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = "default"

class ChatResponse(BaseModel):
    answer: str

class StatusResponse(BaseModel):
    status: str
    message: str

# --- UTILITY: RESET DATA ---
def clean_database():
    """Menghapus database vector dan file sementara."""
    folders_to_delete = [
        "data/raw_pdfs", 
        CHROMA_PATH, 
        PARENT_DOC_STORE_PATH
    ]
    deleted_items = []
    for folder in folders_to_delete:
        if os.path.exists(folder):
            try:
                shutil.rmtree(folder)
                deleted_items.append(folder)
            except Exception as e:
                print(f"Error deleting {folder}: {e}")
    return deleted_items

# --- ENDPOINTS ---

@app.get("/")
def read_root():
    return {"status": "running", "service": "DeepSeek RAG Agent"}

@app.post("/reset", response_model=StatusResponse)
def reset_system():
    """Endpoint untuk mereset database."""
    deleted = clean_database()
    return {
        "status": "success", 
        "message": f"System reset successful. Deleted: {', '.join(deleted)}"
    }

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Endpoint untuk upload PDF dan melakukan indexing."""
    # 1. Validasi File
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    # 2. Reset DB lama (Opsional: Hapus baris ini jika ingin menumpuk dokumen)
    clean_database() 
    
    # 3. Simpan File Sementara
    temp_dir = "data/raw_pdfs"
    os.makedirs(temp_dir, exist_ok=True)
    file_path = os.path.join(temp_dir, file.filename)
    
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
            
        # 4. Proses Dokumen (LlamaParse -> Indexing)
        docs = load_and_split_pdf(file_path)
        
        if docs:
            add_documents_to_db(docs)
            return {
                "status": "success", 
                "message": f"File '{file.filename}' processed and indexed successfully."
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to parse document content.")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Endpoint untuk tanya jawab."""
    try:
        # Panggil Logic LangChain Graph
        inputs = {"question": request.question}
        result = agent_app.invoke(inputs)
        
        # Ambil hasil (sesuaikan key dictionary outputmu)
        final_answer = result.get("generation", "Maaf, tidak ada jawaban.")
        
        return {"answer": final_answer}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- ENTRY POINT ---
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=7860, reload=True)