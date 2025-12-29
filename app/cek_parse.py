import os
from dotenv import load_dotenv
from llama_parse import LlamaParse

load_dotenv()

# GANTI DENGAN FILE PDF KAMU
NAMA_FILE = "data/raw_pdfs/Revisi_Adaptive Low-Rank Adaptation for Parameter-Efficient Fine-Tuning on Indonesian Datasets.pdf" 

def debug_llama_parse():
    print(f"🕵️ Sedang membaca file: {NAMA_FILE}...")
    
    parser = LlamaParse(
        result_type="markdown",
        api_key=os.getenv("LLAMA_CLOUD_API_KEY"),
        verbose=True,
        language="id",
        # Instruksi agar formatnya lebih rapi
        parsing_instruction="""
        The document is an academic paper with a two-column layout.
        Reconstruct the text into a single continuous flow.
        Explicitly format Section Headers (e.g., 'I. INTRODUCTION', 'II. PROPOSED METHOD') using markdown headers (#, ##).
        Do not output header/footer artifacts like page numbers.
        """
    )

    documents = parser.load_data(NAMA_FILE)
    
    if not documents:
        print("❌ Gagal memparsing dokumen.")
        return

    print(f"📄 LlamaParse menemukan {len(documents)} halaman/bagian.")

    # --- PERBAIKAN DI SINI ---
    # Menggabungkan teks dari semua halaman yang ditemukan
    full_text = "\n\n".join([doc.text for doc in documents])
    
    output_filename = "hasil_debug_full.md"
    with open(output_filename, "w", encoding="utf-8") as f:
        f.write(full_text)
        
    print(f"\n✅ SUKSES! Hasil LENGKAP disimpan di '{output_filename}'")
    print("👉 Coba cek file tersebut, harusnya sekarang Bab II, III, dst sudah muncul.")

if __name__ == "__main__":
    debug_llama_parse()