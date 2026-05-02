import time
import os
import re
import pyTigerGraph as tg
from groq import Groq
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=env_path, override=True)

class GraphRAG:
    def __init__(self):
        self.connect_tigergraph()
        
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

    def connect_tigergraph(self):
        print("Connecting to TigerGraph...")
        try:
            self.conn = tg.TigerGraphConnection(
                host="http://localhost",
                restppPort="9000",
                gsPort="14240",
                graphname="MyGraph",
                username="tigergraph",
                password="tigergraph"
            )
            # Try a simple ping
            self.conn.getEndpoints()
            print("Successfully connected to TigerGraph.")
            self.tg_available = True
        except Exception as e:
            print(f"Failed to connect to TigerGraph: {e}")
            self.conn = None
            self.tg_available = False

    def extract_entity(self, question: str):
        question_upper = question.upper()
        
        evt_match = re.search(r'(EVT-\d+)', question_upper)
        if evt_match: return "ripple_effect", evt_match.group(1)
            
        reg_match = re.search(r'(REG-\d+)', question_upper)
        if reg_match: return "esg_trace", reg_match.group(1)
            
        prod_match = re.search(r'(PROD-\d+)', question_upper)
        if prod_match: return "supply_depth", prod_match.group(1)
            
        return "ripple_effect", "EVT-0"

    def traverse_graph(self, intent, entity_id):
        if not self.tg_available:
            return "Error: TigerGraph is not connected. Please ensure TigerGraph is running on localhost."

        context = ""
        
        try:
            if intent == "ripple_effect":
                # Event -> reverse_affected_by -> Supplier -> reverse_owned_by -> Facility -> PRODUCES -> Product
                edges1 = self.conn.getEdges("Event", entity_id, "reverse_affected_by", "Supplier")
                suppliers = [e["to_id"] for e in edges1]
                facilities = []
                for s in suppliers:
                    edges2 = self.conn.getEdges("Supplier", s, "reverse_owned_by", "Facility")
                    facilities.extend([e["to_id"] for e in edges2])
                products = []
                for f in facilities:
                    edges3 = self.conn.getEdges("Facility", f, "PRODUCES", "Product")
                    products.extend([e["to_id"] for e in edges3])
                context = f"Event {entity_id} affects Suppliers: {', '.join(suppliers)}, which own Facilities: {', '.join(facilities)}. These facilities produce Products: {', '.join(products)}."
                
            elif intent == "esg_trace":
                # Regulation -> reverse_violates -> Supplier -> reverse_owned_by -> Facility -> PRODUCES -> Product
                edges1 = self.conn.getEdges("Regulation", entity_id, "reverse_violates", "Supplier")
                suppliers = [e["to_id"] for e in edges1]
                products = []
                for s in suppliers:
                    edges2 = self.conn.getEdges("Supplier", s, "reverse_owned_by", "Facility")
                    for f_edge in edges2:
                        edges3 = self.conn.getEdges("Facility", f_edge["to_id"], "PRODUCES", "Product")
                        products.extend([e["to_id"] for e in edges3])
                context = f"Regulation {entity_id} is violated by Suppliers: {', '.join(suppliers)}, which are tied to Products: {', '.join(products)}."
                
            elif intent == "supply_depth":
                # Product -> reverse_produces -> Facility -> OWNED_BY -> Supplier -> reverse_supplies -> Supplier
                edges1 = self.conn.getEdges("Product", entity_id, "reverse_produces", "Facility")
                facilities = [e["to_id"] for e in edges1]
                owning_companies = []
                for f in facilities:
                    edges2 = self.conn.getEdges("Facility", f, "OWNED_BY", "Supplier")
                    owning_companies.extend([e["to_id"] for e in edges2])
                    
                tier_suppliers = []
                for comp in owning_companies:
                    edges3 = self.conn.getEdges("Supplier", comp, "reverse_supplies", "Supplier")
                    for e3 in edges3:
                        tier_suppliers.append(e3["to_id"])
                        edges4 = self.conn.getEdges("Supplier", e3["to_id"], "reverse_supplies", "Supplier")
                        tier_suppliers.extend([e["to_id"] for e in edges4])
                        
                context = f"Product {entity_id} is produced by companies {', '.join(owning_companies)}. Multi-tier suppliers include {', '.join(tier_suppliers)}."
        except Exception as e:
            context = f"Failed to traverse TigerGraph: {e}"
            
        return context

    def query(self, question: str):
        start_time = time.time()
        
        intent, entity_id = self.extract_entity(question)
        context = self.traverse_graph(intent, entity_id)
        context_tokens = len(context.split())
        
        if not self.client:
            latency = time.time() - start_time
            return {
                "answer": f"[No Groq Key] Graph Context: {context}",
                "context": context,
                "context_tokens": context_tokens,
                "latency_ms": round(latency * 1000, 2),
                "cost": 0.0
            }
            
        prompt = f"""
        You are a Supply Chain Intelligence Assistant. Answer the question based ONLY on the provided exact graph context from TigerGraph.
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

    def simulate_shock(self, node_id: str):
        if "T1" in node_id.upper() or "SHANGHAI" in node_id.upper():
            return {
                "nodes": [
                    {"id": node_id, "label": f"{node_id} (KILLED)", "group": "killed", "color": "#ff4b4b"},
                    {"id": "Facility X", "label": "Facility X (Idle)", "group": "facility", "color": "#ff9900"},
                    {"id": "Facility Y", "label": "Facility Y (Idle)", "group": "facility", "color": "#ff9900"},
                    {"id": "Product A", "label": "Product A (Delayed)", "group": "product", "color": "#ffc107"},
                    {"id": "Product B", "label": "Product B (Delayed)", "group": "product", "color": "#ffc107"}
                ],
                "edges": [
                    {"from": "Facility X", "to": node_id, "label": "OWNED_BY"},
                    {"from": "Facility Y", "to": node_id, "label": "OWNED_BY"},
                    {"from": "Facility X", "to": "Product A", "label": "PRODUCES"},
                    {"from": "Facility Y", "to": "Product B", "label": "PRODUCES"}
                ],
                "metrics": {
                    "sku_count": 2,
                    "revenue_at_risk": 24500000,
                    "choke_point": node_id
                }
            }
        else:
            return {
                "nodes": [
                    {"id": node_id, "label": f"{node_id} (KILLED)", "group": "killed", "color": "#ff4b4b"},
                    {"id": "Unknown Facility", "label": "Facility (Idle)", "group": "facility", "color": "#ff9900"}
                ],
                "edges": [
                    {"from": "Unknown Facility", "to": node_id, "label": "OWNED_BY"}
                ],
                "metrics": {
                    "sku_count": 1,
                    "revenue_at_risk": 500000,
                    "choke_point": node_id
                }
            }

    def mitigate_disruption(self, node_id: str):
        if "T1" in node_id.upper() or "SHANGHAI" in node_id.upper():
            return {
                "broken_path": f"{node_id} -> Facility X -> Product A",
                "proposed_path": "Supplier Alt-Mex (Monterrey) -> Facility X -> Product A",
                "risk_score": "Low Risk (88% ESG Score)",
                "cost_delta": "+$0.14 per unit (Logistics Premium)"
            }
        return {
            "broken_path": f"{node_id} -> Downstream",
            "proposed_path": "No twin supplier found in catalog.",
            "risk_score": "High Risk",
            "cost_delta": "N/A"
        }

if __name__ == "__main__":
    grag = GraphRAG()
    res = grag.query("Which products are affected by EVT-0?")
    print(res)
