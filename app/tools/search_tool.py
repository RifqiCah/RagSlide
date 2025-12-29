from langchain_core.tools import Tool
from app.engine.vector_store import get_retriever # Pastikan ini import yang baru tadi

def get_rag_tool():
    """
    Tool khusus untuk mencari informasi di dalam dokumen PDF lokal (Proposal KKN).
    """
    
    # 1. Ambil Retriever Canggih (Parent-Child)
    retriever = get_retriever()
    
    # 2. Fungsi pencarian
    def search_in_documents(query: str):
        # Cari dokumen yang relevan
        docs = retriever.invoke(query)
        
        if not docs:
            return "Maaf, informasi tersebut tidak ditemukan dalam dokumen yang tersedia."
            
        # Gabungkan hasil (Content dari Parent Docs)
        # Tambahkan metadata source biar jelas dapat dari file mana
        results = []
        for d in docs:
            source = d.metadata.get('source', 'Unknown File')
            results.append(f"[Sumber: {source}]\nIsi: {d.page_content}")
            
        return "\n\n---\n\n".join(results)

    # 3. Return sebagai Tool
    return Tool(
        name="search_documents", # Nama tool harus jelas
        func=search_in_documents,
        description="Gunakan alat ini untuk mencari informasi spesifik di dalam dokumen proposal/laporan yang telah di-upload."
    )