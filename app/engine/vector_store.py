import os
import sys
import pickle # <--- Kita pakai fungsi bawaan ini langsung
from typing import List

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# --- LANGCHAIN CORE & MAIN ---
from langchain_core.documents import Document
from langchain.retrievers.parent_document_retriever import ParentDocumentRetriever
from langchain.storage import LocalFileStore, EncoderBackedStore 

# --- LANGCHAIN INTEGRATIONS ---
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# --- CONFIG ---
from app.config.settings import (
    CHROMA_PATH, 
    EMBEDDING_MODEL, 
    PARENT_DOC_STORE_PATH,
    PARENT_CHUNK_SIZE,
    CHILD_CHUNK_SIZE,
    CHUNK_OVERLAP
)

def get_vector_store():
    model_kwargs = {'device': 'cpu'} 
    encode_kwargs = {'normalize_embeddings': True}

    embedding_function = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs
    )
    
    vector_store = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embedding_function,
        collection_name="deepseek_rag_collection"
    )
    
    return vector_store

def get_retriever():
    vectorstore = get_vector_store()
    
    if not os.path.exists(PARENT_DOC_STORE_PATH):
        os.makedirs(PARENT_DOC_STORE_PATH)

    # 1. Storage Fisik
    fs = LocalFileStore(PARENT_DOC_STORE_PATH)

    # 2. Storage Cerdas
    # PERBAIKAN FINAL: Gunakan 4 argumen terpisah secara eksplisit
    store = EncoderBackedStore(
        store=fs,
        key_encoder=lambda x: x,
        value_serializer=pickle.dumps,      # Fungsi untuk ubah ke bytes
        value_deserializer=pickle.loads     # Fungsi untuk kembalikan ke object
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
        retriever.add_documents(raw_docs)
        print("💾 Data berhasil disimpan! (Child Vector di Chroma, Parent Text di FileStore)")
        
    except Exception as e:
        print(f"❌ Error saat menyimpan ke database: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e