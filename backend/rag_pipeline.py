import json
import os
import time
from langchain.schema import Document
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from groq import Groq
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=env_path, override=True)

class TraditionalRAG:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vectorstore = None
        self.index_path = os.path.join(os.path.dirname(__file__), "../data/faiss_index")
        
        api_key = os.getenv("GROQ_API_KEY", "").strip('"').strip("'")
        
        if not api_key:
            print("WARNING: GROQ_API_KEY not set!")
            self.client = None
        else:
            try:
                self.client = Groq(api_key=api_key)
                self.model_name = "llama-3.1-8b-instant"
            except Exception as e:
                print(f"Failed to initialize Groq client: {e}")
                self.client = None
            
    def load_data(self):
        if os.path.exists(self.index_path):
            print("Loading FAISS index from disk...")
            self.vectorstore = FAISS.load_local(self.index_path, self.embeddings, allow_dangerous_deserialization=True)
            print("FAISS index loaded.")
            return

        print("Building FAISS index (this may take a minute)...")
        data_path = os.path.join(os.path.dirname(__file__), "../data/hackathon_dataset.json")
        if not os.path.exists(data_path):
            print("Dataset not found. Please run generate_dataset.py first.")
            return
            
        with open(data_path, "r") as f:
            data = json.load(f)
            
        docs = []
        for v_type, vertices in data["vertices"].items():
            for v in vertices:
                text = f"{v_type}: " + ", ".join([f"{k}={v}" for k, v in v.items()])
                docs.append(Document(page_content=text, metadata={"type": v_type, "id": v["id"]}))
                
        for e_type, edges in data["edges"].items():
            for e in edges:
                text = f"Relationship {e_type}: from {e['from']} to {e['to']}"
                docs.append(Document(page_content=text, metadata={"type": "Relationship"}))
                
        print(f"Created {len(docs)} documents. Building index...")
        self.vectorstore = FAISS.from_documents(docs, self.embeddings)
        self.vectorstore.save_local(self.index_path)
        print("FAISS index built and saved to disk.")
        
    def query(self, question: str, top_k=20):
        if not self.vectorstore:
            self.load_data()
            
        start_time = time.time()
        
        if self.vectorstore:
            docs = self.vectorstore.similarity_search(question, k=top_k)
            context = "\n".join([d.page_content for d in docs])
        else:
            context = "No data available."
            
        context_tokens = len(context.split())
        
        if not self.client:
            latency = time.time() - start_time
            return {
                "answer": "GROQ_API_KEY not set. Mock answer.",
                "context": context,
                "context_tokens": context_tokens,
                "latency_ms": round(latency * 1000, 2),
                "cost": 0.0
            }
            
        prompt = f"""
        You are a Supply Chain Intelligence Assistant. Answer the question based ONLY on the provided context.
        Context:
        {context}
        
        Question: {question}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
            )
            answer = response.choices[0].message.content
            
            usage = response.usage
            in_tokens = usage.prompt_tokens if hasattr(usage, 'prompt_tokens') else 0
            out_tokens = usage.completion_tokens if hasattr(usage, 'completion_tokens') else 0
            cost = (in_tokens / 1_000_000) * 0.05 + (out_tokens / 1_000_000) * 0.08
            
        except Exception as e:
            answer = f"Error calling Groq: {e}"
            cost = 0.0
            
        latency = time.time() - start_time
        
        return {
            "answer": answer,
            "context": context,
            "context_tokens": context_tokens,
            "latency_ms": round(latency * 1000, 2),
            "cost": cost
        }

if __name__ == "__main__":
    rag = TraditionalRAG()
    res = rag.query("Which products are affected by EVT-0?")
    print(res)
