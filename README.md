# 📑 RagSlide

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi)
![LangChain](https://img.shields.io/badge/LangChain-Parent%20Retriever-orange)
![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek%20V3-blueviolet)

**RagSlide** is a high-fidelity, stateful **Retrieval-Augmented Generation (RAG)** system engineered for precision. 

It moves beyond basic RAG by implementing a **Parent-Child Document Retrieval** strategy. This decouples the chunks used for vector search (small, precise) from the chunks used for LLM generation (large, context-rich). Orchestrated by **LangGraph** and powered by **DeepSeek-V3**, it delivers reasoning-based answers from complex PDFs parsed via **LlamaParse**.

## 🚀 Key Features

* **🧩 Parent-Child Indexing Strategy:** Implements `ParentDocumentRetriever` to maximize retrieval accuracy.
    * *Child Chunks:* Small vectors for precise similarity search.
    * *Parent Chunks:* Full context retrieved from `LocalFileStore` passed to the LLM.
* **🧠 Stateful Reasoning:** Uses **LangGraph** to maintain conversation state and perform reasoning loops, allowing the agent to "think" before answering.
* **📄 Complex Layout Parsing:** Integrates **LlamaParse** to accurately extract tables and layouts from PDFs that standard parsers miss.
* **☁️ Hugging Face Spaces Ready:** Engineered with robust path handling (using `/tmp` storage) for seamless deployment on serverless environments like Hugging Face Spaces.
* **🐳 Containerized Backend:** Fully Dockerized **FastAPI** application with **ChromaDB** integration.

## 🛠️ Tech Stack

* **LLM:** DeepSeek-V3
* **Orchestration:** LangChain, LangGraph
* **Retrieval Strategy:** Parent-Document Retriever (Child-Vector / Parent-Doc)
* **Vector Database:** ChromaDB (Persistent)
* **Document Store:** LocalFileStore (Pickle)
* **Backend:** FastAPI
* **Parsing:** LlamaParse

## 🏗️ Architecture: Parent-Child Retrieval

The system splits documents into two levels to balance **search precision** and **context quality**:

```mermaid
graph TD
    subgraph Ingestion ["Ingestion Pipeline"]
        A[PDF Docs] -->|LlamaParse| B(Raw Text)
        B --> C{Parent Splitter}
        C -->|Large Chunks| D[("FileStore (Parent Docs)")]
        C --> E{Child Splitter}
        E -->|Small Chunks| F[("ChromaDB (Child Vectors)")]
    end

    subgraph Retrieval ["Query Pipeline"]
        G[User Query] --> H(Vector Search)
        H <-->|Match Child ID| F
        H -->|Lookup Parent ID| D
        D -->|Retrieve Full Context| I[DeepSeek-V3]
        I --> J[Final Answer]
    end

⚙️ Installation & Setup
Prerequisites
Docker & Docker Compose

Python 3.10+

API Keys: DeepSeek, LlamaCloud

1. Clone & Config
Bash

git clone [https://github.com/RifqiCah/RagSlide.git](https://github.com/RifqiCah/RagSlide.git)
cd RagSlide
Create a .env file:

Code snippet

DEEPSEEK_API_KEY=your_key
LLAMA_CLOUD_API_KEY=your_key
2. Run with Docker
Bash

docker-compose up --build
3. Local Development
Bash

pip install -r requirements.txt
uvicorn app.engine.main:app --reload