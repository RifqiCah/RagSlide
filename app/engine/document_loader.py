import os
from llama_parse import LlamaParse
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_core.documents import Document
from app.config.settings import LLAMA_CLOUD_API_KEY

def load_and_split_pdf(file_path):
    """
    Menggunakan LlamaParse untuk mengubah PDF menjadi Markdown terstruktur.
    Output: List of Documents (Per Header/Bab), siap dijadikan PARENT DOCS.
    """
    if not LLAMA_CLOUD_API_KEY:
        raise ValueError("❌ LLAMA_CLOUD_API_KEY belum di-set di .env!")

    try:
        print(f"🦙 Memulai LlamaParse untuk file: {os.path.basename(file_path)}...")
        
        # 1. Setup Parser (Output Markdown)
        parser = LlamaParse(
            api_key=LLAMA_CLOUD_API_KEY,
            result_type="markdown",
            verbose=True,
            language="id"
        )

        # 2. Parse Dokumen
        json_objs = parser.load_data(file_path)
        # Gabungkan semua halaman jadi satu teks markdown panjang dulu
        markdown_text = "\n\n".join([t.text for t in json_objs])
        
        print("✅ LlamaParse Selesai! Membagi berdasarkan Header/Bab...")

        # 3. STRATEGI: Logical Splitting (Berdasarkan Bab)
        # Ini BAGUS untuk Parent Document. Jadi 1 Parent = 1 Sub-Bab.
        headers_to_split_on = [
            ("#", "Header 1"),      # Bab Utama
            ("##", "Header 2"),     # Sub Bab
            ("###", "Header 3"),    # Sub-sub Bab
        ]

        markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
        md_header_splits = markdown_splitter.split_text(markdown_text)

        # Tambahkan metadata source (penting agar kita tahu ini file mana)
        for doc in md_header_splits:
            doc.metadata["source"] = file_path

        # 4. STOP DI SINI! 
        # JANGAN pakai RecursiveCharacterTextSplitter di sini.
        # Biarkan md_header_splits ini menjadi "Parent Documents" kita.
        
        print(f"📦 Berhasil memproses menjadi {len(md_header_splits)} Bagian Logis (Parent Docs).")
        return md_header_splits
        
    except Exception as e:
        print(f"❌ Error loading PDF with LlamaParse: {str(e)}")
        return []