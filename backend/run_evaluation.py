import json
import os
import time
from llm_pipeline import LLMPipeline
from rag_pipeline import TraditionalRAG
from graphrag_pipeline import GraphRAG
import evaluate
from groq import Groq

# Initialize evaluation metrics
try:
    bertscore = evaluate.load("bertscore")
except Exception as e:
    print(f"Warning: Could not load bertscore. Ensure evaluate and bert_score packages are installed: {e}")
    bertscore = None

class EvaluationEngine:
    def __init__(self):
        print("Initializing Evaluation Engine & Pipelines...")
        self.llm = LLMPipeline()
        self.rag = TraditionalRAG()
        self.grag = GraphRAG()
        
        api_key = os.getenv("GROQ_API_KEY", "").strip('"').strip("'")
        self.judge_client = Groq(api_key=api_key) if api_key else None
        
    def llm_as_a_judge(self, question, expected, actual):
        if not self.judge_client: return 0
        prompt = f"""
        You are an evaluator.
        Question: {question}
        Expected Answer: {expected}
        Actual Answer: {actual}
        
        Does the Actual Answer correctly and factually align with the Expected Answer?
        Reply ONLY with "PASS" or "FAIL".
        """
        try:
            res = self.judge_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}]
            ).choices[0].message.content.strip().upper()
            return 1 if "PASS" in res else 0
        except:
            return 0

    def run_evaluation(self):
        eval_path = os.path.join(os.path.dirname(__file__), "../data/qa_evaluation_set.json")
        with open(eval_path, "r") as f:
            eval_set = json.load(f)
            
        results = {
            "llm": {"latency": [], "tokens": [], "cost": [], "pass_rate": 0, "bertscore": 0, "answers": [], "refs": []},
            "rag": {"latency": [], "tokens": [], "cost": [], "pass_rate": 0, "bertscore": 0, "answers": [], "refs": []},
            "graphrag": {"latency": [], "tokens": [], "cost": [], "pass_rate": 0, "bertscore": 0, "answers": [], "refs": []}
        }
        
        print(f"Starting evaluation on {len(eval_set)} questions...")
        
        pass_counts = {"llm": 0, "rag": 0, "graphrag": 0}
        
        for idx, qa in enumerate(eval_set):
            q = qa["question"]
            expected = qa["expected"]
            print(f"Running [{idx+1}/{len(eval_set)}]: {q}")
            
            # Run LLM
            res_llm = self.llm.query(q)
            results["llm"]["latency"].append(res_llm["latency_ms"])
            results["llm"]["tokens"].append(res_llm["context_tokens"])
            results["llm"]["cost"].append(res_llm["cost"])
            results["llm"]["answers"].append(res_llm["answer"])
            results["llm"]["refs"].append(expected)
            pass_counts["llm"] += self.llm_as_a_judge(q, expected, res_llm["answer"])
            
            # Run RAG
            res_rag = self.rag.query(q)
            results["rag"]["latency"].append(res_rag["latency_ms"])
            results["rag"]["tokens"].append(res_rag["context_tokens"])
            results["rag"]["cost"].append(res_rag["cost"])
            results["rag"]["answers"].append(res_rag["answer"])
            results["rag"]["refs"].append(expected)
            pass_counts["rag"] += self.llm_as_a_judge(q, expected, res_rag["answer"])
            
            # Run GraphRAG
            res_grag = self.grag.query(q)
            results["graphrag"]["latency"].append(res_grag["latency_ms"])
            results["graphrag"]["tokens"].append(res_grag["context_tokens"])
            results["graphrag"]["cost"].append(res_grag["cost"])
            results["graphrag"]["answers"].append(res_grag["answer"])
            results["graphrag"]["refs"].append(expected)
            pass_counts["graphrag"] += self.llm_as_a_judge(q, expected, res_grag["answer"])
            
            time.sleep(0.5) # rate limit mitigation
            
        total_q = len(eval_set)
        
        # Calculate Averages and BERTScore
        for pipe in ["llm", "rag", "graphrag"]:
            results[pipe]["pass_rate"] = (pass_counts[pipe] / total_q) * 100
            results[pipe]["avg_latency"] = sum(results[pipe]["latency"]) / total_q
            results[pipe]["avg_tokens"] = sum(results[pipe]["tokens"]) / total_q
            results[pipe]["total_cost"] = sum(results[pipe]["cost"])
            
            if bertscore:
                print(f"Calculating BERTScore for {pipe}...")
                try:
                    b_score = bertscore.compute(predictions=results[pipe]["answers"], references=results[pipe]["refs"], lang="en", rescale_with_baseline=True)
                    # Use F1 mean
                    results[pipe]["bertscore"] = sum(b_score["f1"]) / len(b_score["f1"])
                except Exception as e:
                    print(f"BERTScore failed for {pipe}: {e}")
                    results[pipe]["bertscore"] = 0
            else:
                results[pipe]["bertscore"] = 0
                
            # Clean up raw data to keep json small
            del results[pipe]["answers"]
            del results[pipe]["refs"]
            del results[pipe]["latency"]
            del results[pipe]["tokens"]
            del results[pipe]["cost"]
            
        out_path = os.path.join(os.path.dirname(__file__), "../data/eval_results.json")
        with open(out_path, "w") as f:
            json.dump(results, f, indent=2)
            
        print(f"Evaluation Complete! Saved to {out_path}")
        print(json.dumps(results, indent=2))

if __name__ == "__main__":
    eng = EvaluationEngine()
    eng.run_evaluation()
