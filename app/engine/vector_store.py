import os
import sys
import pickle 
import shutil # Tambahan untuk bersih-bersih folder jika perlu
from typing import List

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# --- LANGCHAIN CORE & MAIN ---
from langchain_core.documents import Document
from langchain.retrievers import ParentDocumentRetriever 
from langchain.storage import LocalFileStore, EncoderBackedStore 

# --- LANGCHAIN INTEGRATIONS ---
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# --- CONFIG ---
from app.config.settings import (
    EMBEDDING_MODEL, 
    PARENT_CHUNK_SIZE,
    CHILD_CHUNK_SIZE,
    CHUNK_OVERLAP
)

# --- 🔥 FIX: OVERRIDE PATH UNTUK HUGGING FACE SPACES 🔥 ---
# Di HF Spaces, kita TIDAK BISA menulis di folder root "./"
# Kita harus menggunakan folder "/tmp"
TEMP_DIR = "/tmp"

# 1. Path untuk ChromaDB (SQLite)
SAFE_CHROMA_PATH = os.path.join(TEMP_DIR, "chroma_db_store")

# 2. Path untuk Parent Document (File Store)
SAFE_PARENT_DOC_PATH = os.path.join(TEMP_DIR, "parent_doc_store")

def get_vector_store():
    model_kwargs = {'device': 'cpu'} 
    encode_kwargs = {'normalize_embeddings': True}

    embedding_function = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs
    )
    
    # Pastikan folder ada
    if not os.path.exists(SAFE_CHROMA_PATH):
        os.makedirs(SAFE_CHROMA_PATH)

    vector_store = Chroma(
        persist_directory=SAFE_CHROMA_PATH, # Gunakan path /tmp
        embedding_function=embedding_function,
        collection_name="deepseek_rag_collection"
    )
    
    return vector_store

def get_retriever():
    vectorstore = get_vector_store()
    
    # Pastikan folder Parent Store ada di /tmp
    if not os.path.exists(SAFE_PARENT_DOC_PATH):
        os.makedirs(SAFE_PARENT_DOC_PATH)

    # 1. Storage Fisik (Gunakan path /tmp)
    fs = LocalFileStore(SAFE_PARENT_DOC_PATH)

    # 2. Storage Cerdas
    store = EncoderBackedStore(
        store=fs,
        key_encoder=lambda x: x,
        value_serializer=pickle.dumps,
        value_deserializer=pickle.loads
    )
    
    # 3. Splitter
    child_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHILD_CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    parent_splitter = RecursiveCharacterTextSplitter(
        chunk_size=PARENT_CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    # 4. Retriever
    retriever = ParentDocumentRetriever(
        vectorstore=vectorstore,
        docstore=store,
        child_splitter=child_splitter,
        parent_splitter=parent_splitter,
    )
    
    return retriever

def add_documents_to_db(raw_docs: List[Document]):
    if not raw_docs:
        print("⚠️ Peringatan: Tidak ada dokumen untuk disimpan.")
        return

    print(f"🚀 Memulai indexing {len(raw_docs)} dokumen induk dengan strategi Parent-Child...")
    
    try:
        retriever = get_retriever()
        
        # Tambahkan dokumen (Chroma akan otomatis menulis ke /tmp/chroma_db_store)
        retriever.add_documents(raw_docs)
        
        print("💾 Data berhasil disimpan! (Child Vector di Chroma, Parent Text di FileStore)")
        print(f"   📂 Lokasi DB: {SAFE_CHROMA_PATH}")
        
    except Exception as e:
        print(f"❌ Error saat menyimpan ke database: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e