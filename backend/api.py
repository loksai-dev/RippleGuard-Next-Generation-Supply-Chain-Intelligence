from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
import os
from dotenv import load_dotenv

load_dotenv()

sys.path.append(os.path.dirname(__file__))
from cognee_pipeline import CogneeMemoryPipeline
from rag_pipeline import TraditionalRAG
from graphrag_pipeline import GraphRAG
from llm_pipeline import LLMPipeline

app = FastAPI(title="RippleGuard GraphRAG API")

# Initialize pipelines
print("Initializing pipelines...")
try:
    llm = LLMPipeline()
    rag = TraditionalRAG()
    grag = GraphRAG()
    cognee = CogneeMemoryPipeline()
except Exception as e:
    print(f"Error initializing pipelines: {e}")
    llm, rag, grag, cognee = None, None, None, None

class QueryRequest(BaseModel):
    query: str
    method: str  # "llm", "rag", "graphrag", "cognee", or "all"

class NodeRequest(BaseModel):
    node_id: str

@app.post("/query")
def process_query(req: QueryRequest):
    if not rag or not grag or not llm:
        raise HTTPException(status_code=500, detail="Core pipelines (LLM, RAG, GraphRAG) not initialized correctly.")
        
    result = {}
    
    # 1. LLM Only (Baseline)
    if req.method in ["all", "llm"]:
        try:
            result["llm"] = llm.query(req.query)
        except Exception as e:
            result["llm"] = {"error": str(e)}

    # 2. Traditional RAG
    if req.method in ["rag", "all"]:
        try:
            result["rag"] = rag.query(req.query)
        except Exception as e:
            result["rag"] = {"error": str(e)}
            
    # 3. GraphRAG
    if req.method in ["graphrag", "all"]:
        try:
            result["graphrag"] = grag.query(req.query)
        except Exception as e:
            result["graphrag"] = {"error": str(e)}

    # Cognee (Kept Separate)
    if req.method == "cognee":
        try:
            result["cognee"] = cognee.query(req.query)
        except Exception as e:
            result["cognee"] = {"error": str(e)}
            
    return result

@app.post("/simulate_shock")
def simulate_shock(req: NodeRequest):
    if not grag:
        raise HTTPException(status_code=500, detail="GraphRAG not initialized.")
    return grag.simulate_shock(req.node_id)

@app.post("/mitigate")
def mitigate(req: NodeRequest):
    if not grag:
        raise HTTPException(status_code=500, detail="GraphRAG not initialized.")
    return grag.mitigate_disruption(req.node_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
