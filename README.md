# RippleGuard: GraphRAG Intelligence System

RippleGuard is a next-generation supply chain intelligence platform designed to highlight the superiority of GraphRAG architectures over traditional retrieval techniques. By utilizing TigerGraph for multi-hop graph traversal and Groq's high-speed inference, the system can extract complex relationships between components, events, and suppliers.

## 📐 Architecture Diagram

```mermaid
graph TD
    %% Define Styles
    classDef frontend fill:#0d1323,stroke:#00ff87,stroke-width:2px,color:#fff
    classDef backend fill:#0d1323,stroke:#60efff,stroke-width:2px,color:#fff
    classDef db fill:#2a113a,stroke:#ff9900,stroke-width:2px,color:#fff
    classDef ext fill:#1e1e1e,stroke:#ff4b4b,stroke-width:2px,color:#fff

    %% Components
    UI[Streamlit Frontend Interface]:::frontend
    API[FastAPI Gateway]:::backend
    
    %% Pipelines
    LLM_P[LLM-Only Pipeline]:::backend
    RAG_P[Traditional RAG Pipeline]:::backend
    GRAG_P[GraphRAG Pipeline]:::backend
    
    %% Databases
    FAISS[(FAISS Vector Store)]:::db
    TG[(TigerGraph Engine / NetworkX)]:::db
    
    %% External
    GROQ[Groq Inference Engine <br> Llama-3]:::ext

    %% Connections
    UI -- "/query" --> API
    API --> LLM_P
    API --> RAG_P
    API --> GRAG_P
    
    RAG_P -- "Similarity Search" --> FAISS
    GRAG_P -- "Multi-Hop Traversal" --> TG
    
    LLM_P -- "Raw Context" --> GROQ
    RAG_P -- "Vector Context" --> GROQ
    GRAG_P -- "Graph Context" --> GROQ
    
    GROQ -. "Response & Tokens" .-> API
    API -. "JSON" .-> UI
```

## 🚀 Setup & Installation

1. Create a virtual environment and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure `.env` with your API Keys:
   ```env
   GROQ_API_KEY="your_groq_api_key_here"
   ```
3. Generate the Hackathon dataset:
   ```bash
   python data/generate_dataset.py
   ```
4. Start the backend:
   ```bash
   python backend/api.py
   ```
5. Start the frontend:
   ```bash
   streamlit run frontend/app.py
   ```
