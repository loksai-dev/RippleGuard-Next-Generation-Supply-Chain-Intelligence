import os
import time
from groq import Groq
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=env_path, override=True)

class LLMPipeline:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY", "").strip('"').strip("'")
        if not api_key:
            print("WARNING: GROQ_API_KEY not set!")
            self.client = None
        else:
            try:
                self.client = Groq(api_key=api_key)
                # Hackathon Requirement: llama-3.1-8b-instant
                self.model_name = "llama-3.1-8b-instant" 
            except Exception as e:
                print(f"Failed to initialize Groq client: {e}")
                self.client = None
                
    def query(self, question: str):
        start_time = time.time()
        
        context_tokens = 0
        prompt = f"""
        You are a Supply Chain Intelligence Assistant. Answer the question to the best of your knowledge.
        
        Question: {question}
        """
        
        if not self.client:
            latency = time.time() - start_time
            return {
                "answer": "GROQ_API_KEY not set. Mock answer.",
                "context_tokens": 0,
                "latency_ms": round(latency * 1000, 2),
                "cost": 0.0
            }
            
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
            )
            answer = response.choices[0].message.content
            
            # Calculate tokens and cost
            # Llama 3.1 8b instant pricing: $0.05 / 1M input, $0.08 / 1M output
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
            "context_tokens": 0,
            "latency_ms": round(latency * 1000, 2),
            "cost": cost
        }

if __name__ == "__main__":
    llm = LLMPipeline()
    print(llm.query("Which products are affected by EVT-0?"))
