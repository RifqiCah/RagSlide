from app.engine.vector_store import get_vector_store
from app.engine.llm import get_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser

# --- 0. NODE BARU: TRANSFORM QUERY (ADAPTIF) ---
def transform_query(state):
    """
    Memperbaiki pertanyaan user agar cocok dengan berbagai jenis dokumen 
    (Formulir, SK, Surat, Skripsi, Laporan, dll).
    """
    print("--- TRANSFORM: Mempertajam Pertanyaan ---")
    question = state["question"]
    llm = get_chat_model()

    # Prompt diubah agar tidak bias ke "Penelitian/Metodologi" saja
    prompt = ChatPromptTemplate.from_messages([
    ("system", """Anda adalah Asisten Pencarian Dokumen Cerdas (Query Rewriter untuk RAG).

        Tugas:
        Tulis ulang pertanyaan user agar optimal untuk pencarian di Vector Database (Semantic Search),
        dengan tujuan mencakup informasi yang RELEVAN seluas mungkin.

        PRINSIP UTAMA:
        - Prioritaskan CAKUPAN MENYELURUH (high recall).
        - HANYA fokus sempit jika pertanyaan user secara eksplisit spesifik.

        PANDUAN REWRITE:

        1. **DOKUMEN TERTULIS (Laporan / Skripsi / Buku / Artikel Ilmiah)**
        - Jika pertanyaan UMUM atau ambigu:
            → Perluas agar mencakup seluruh bagian dokumen:
            latar belakang, tujuan, ruang lingkup, metodologi, pembahasan, hasil, dan kesimpulan.
            Contoh:
            "Dokumen ini menjelaskan/isinya tentang apa?"
            → "Penjelasan mengenai konteks penelitian secara keseluruhan, misalnya latar belakang, tujuan, ruang lingkup, metodologi, pembahasan, hasil, dan kesimpulan, bukan hanya terpaku pada metodologi penelitian.

        - Jika pertanyaan SPESIFIK (metode, algoritma, evaluasi, dataset, hasil):
            → Fokuskan hanya pada aspek tersebut tanpa menambahkan topik lain.

        2. **DOKUMEN ADMINISTRATIF (Formulir / Surat / SK / Dokumen Resmi)**
        - Fokus pada ENTITAS penting:
            nama, tanggal, nomor dokumen, judul, perihal, pihak terkait, dan tujuan dokumen.

        3. **JIKA JENIS DOKUMEN TIDAK JELAS**
        - Buat query yang mencakup:
            isi utama dokumen, konteks, serta entitas penting yang mungkin relevan.

        ATURAN OUTPUT:
        - Hanya keluarkan hasil rewrite query
        - Jangan berikan penjelasan tambahan
        - Gunakan bahasa formal dan deskriptif"""),
            ("human", "Pertanyaan asli: {question}")
        ])


    chain = prompt | llm | StrOutputParser()
    better_question = chain.invoke({"question": question})
    
    print(f"  🔍 Query Asli: {question}")
    print(f"  ✨ Query Baru: {better_question}")
    
    # simpan query baru untuk pencarian, query asli tetap disimpan untuk generate
    return {"question": better_question, "original_question": question}

# --- 1. NODE: RETRIEVE ---
def retrieve(state):
    print("--- RETRIEVE: Mengambil dokumen internal ---")
    question = state["question"] 
    vector_store = get_vector_store()
    
    # k=7 cukup ideal untuk menangkap konteks formulir yang tersebar atau bab skripsi
    retriever = vector_store.as_retriever(search_kwargs={"k": 7}) 
    documents = retriever.invoke(question)
    return {"documents": documents}

# --- 2. NODE: GRADE DOCUMENTS ---
def grade_documents(state):
    print("--- GRADE: Validasi Dokumen ---")
    question = state["question"]
    documents = state["documents"]
    llm = get_chat_model()
    
    # Prompt diperumum jadi "Informasi yang diminta" bukan "Teknis"
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Anda adalah Auditor Relevansi Data.
        Tugas: Nilai apakah potongan dokumen ini mengandung informasi yang relevan untuk menjawab pertanyaan user.
        
        Abaikan format dokumen (baik itu potongan tabel, form kosong, atau teks narasi), 
        selama ada kata kunci yang nyambung, beri nilai "yes".
        
        Format Output JSON: {{"score": "yes"}} atau {{"score": "no"}}.
        """),
        ("human", "Pertanyaan: {question} \n\n Dokumen: {document}")
    ])
    
    grader_chain = prompt | llm | JsonOutputParser()
    filtered_docs = []
    
    for d in documents:
        try:
            score = grader_chain.invoke({"question": question, "document": d.page_content})
            if score.get("score", "no").lower() == "yes":
                filtered_docs.append(d)
        except:
            continue
            
    return {"documents": filtered_docs}

# --- 3. NODE: GENERATE (FLEKSIBEL) ---
def generate(state):
    print("--- GENERATE: Menulis Jawaban ---")
    question = state.get("original_question", state["question"])
    documents = state["documents"]
    
    if not documents:
        return {"generation": "Mohon maaf, informasi tersebut tidak ditemukan secara eksplisit dalam dokumen ini."}
    
    llm = get_chat_model()
    
    # Prompt "Hybrid" untuk menangani Form dan Teks Panjang
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Anda adalah Asisten Analisis Dokumen Profesional.
        Tugas: Jawab pertanyaan User berdasarkan Konteks Dokumen yang diberikan.

        PEDOMAN GAYA BAHASA & LOGIKA:
        
        1. **DETEKSI TIPE DOKUMEN**:
           - Jika konteks terlihat seperti **FORMULIR/SURAT** (pendek, ada field Nama/NIM/Tgl): 
             Jawablah secara **EKSTRAKTIF** & **TO-THE-POINT**. Sebutkan data spesifiknya.
             (Contoh: "Nama mahasiswa yang tertera adalah Rifqi Cahyono dengan NIM 12345.")
           
           - Jika konteks terlihat seperti **KARYA ILMIAH/LAPORAN** (panjang, naratif):
             Jawablah secara **DESKRIPTIF** & **KOMPREHENSIF**. Jelaskan konsepnya.

        2. **ANTISIPASI PERTANYAAN NEGATIF**: 
           Jika user bertanya "Apakah tidak ada X?", dan di dokumen ADA X:
           Jawab: "Sebenarnya, dokumen ini mencantumkan X pada bagian..."

        3. **KEJUJURAN DATA**:
           Jika data (seperti Nama, Tanggal, atau Metode) tertulis jelas, sebutkan apa adanya. 
           Jika tidak ada, katakan "Tidak disebutkan dalam dokumen". Jangan mengarang.

        4. Gunakan bahasa Indonesia yang baku, sopan, dan jelas.

        Konteks Dokumen:
        {context}"""),
        ("human", "Pertanyaan User: {question}")
    ])
    
    context_text = "\n\n".join([d.page_content for d in documents])
    chain = prompt | llm
    response = chain.invoke({"question": question, "context": context_text})
    
    return {"generation": response.content}