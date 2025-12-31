# 📑 RagSlide

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?logo=docker)
![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek%20V3-blueviolet)

**RagSlide** is a high-fidelity, stateful **Retrieval-Augmented Generation (RAG)** system designed to handle complex document structures. Unlike traditional RAG pipelines, RagSlide utilizes **LangGraph** to orchestrate reasoning loops and **LlamaParse** to accurately ingest complex PDF layouts (tables, charts), powered by the reasoning capabilities of **DeepSeek-V3**.

## 🚀 Key Features

* **🧠 Stateful Reasoning Loops:** Leverages **LangGraph** to create agentic workflows that can reason, reflect, and iterate on queries rather than just performing simple similarity searches.
* **📄 Complex Document Parsing:** Solves the "PDF table problem" by integrating **LlamaParse**, ensuring that tables and structural layouts are preserved during the ingestion process.
* **🤖 DeepSeek-V3 Integration:** Powered by DeepSeek's advanced MoE (Mixture-of-Experts) model for cost-effective yet high-performance reasoning.
* **⚡ High-Performance Backend:** Built with **FastAPI** for asynchronous handling of requests.
* **🐳 Production Ready:** Fully containerized using **Docker** for easy deployment (compatible with Hugging Face Spaces).
* **🗄️ Vector Storage:** Uses **ChromaDB** for efficient and scalable vector embeddings retrieval.

## 🛠️ Tech Stack

* **LLM:** DeepSeek-V3
* **Orchestration:** LangChain, LangGraph
* **ETL & Parsing:** LlamaParse (LlamaIndex)
* **Vector Database:** ChromaDB
* **Backend Framework:** FastAPI
* **Containerization:** Docker

## 🏗️ Architecture

```mermaid
graph TD
    A[PDF Documents] -->|Complex Layout Extraction| B(LlamaParse)
    B -->|Structured Data| C(Text Splitter)
    C -->|Embeddings| D[(ChromaDB)]
    
    E[User Query] --> F[FastAPI Endpoint]
    F --> G{LangGraph Agent}
    
    G <-->|Retrieve Context| D
    G <-->|Reasoning Loop| H[DeepSeek-V3]
    
    G -->|Final Answer| I[Client Response]