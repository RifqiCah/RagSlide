from langgraph.graph import END, StateGraph
from typing import TypedDict, List, Optional
from langchain_core.documents import Document

# Import node baru transform_query
from app.agent.nodes import retrieve, grade_documents, generate, transform_query

class GraphState(TypedDict):
    question: str
    original_question: Optional[str] # Tambahan state untuk simpan pertanyaan asli
    generation: str
    documents: List[Document]

workflow = StateGraph(GraphState)

# 1. Tambah Node
workflow.add_node("transform_query", transform_query) # Node Baru
workflow.add_node("retrieve", retrieve)
workflow.add_node("grade_documents", grade_documents)
workflow.add_node("generate", generate)

# 2. Sambungkan Kabel
# Start -> Transform Query (Pertajam pertanyaan dulu)
workflow.set_entry_point("transform_query")

# Transform -> Retrieve (Cari pakai pertanyaan tajam)
workflow.add_edge("transform_query", "retrieve")

# Sisanya sama
workflow.add_edge("retrieve", "grade_documents")
workflow.add_edge("grade_documents", "generate")
workflow.add_edge("generate", END)

# 3. Compile
app = workflow.compile()