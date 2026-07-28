import os
import sys
import json
 
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "generation"))
sys.path.append(os.path.join(_THIS_DIR, "..", "retrieval"))
sys.path.append(os.path.join(_THIS_DIR, "..", "indexing"))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
 
from langchain_google_genai import ChatGoogleGenerativeAI
from generate import generate_answer
from hybrid_search import load_all_chunks, get_dense_index
from sparse_index import SparseIndex
from llm_utils import extract_text, invoke_with_retry
 
CORRECTNESS_PROMPT = """You are grading whether a generated answer matches
the intent of a golden/reference answer. Respond with ONLY a number from
0 to 1, no other text.
 
Question: {question}
Golden answer: {golden}
Generated answer: {generated}
 
Correctness score (0 to 1):"""
 
 
def score_correctness(question, golden_answer, generated_answer, model="gemini-flash-lite-latest"):
    if golden_answer is None:
        return 1.0 if generated_answer is None else 0.0
 
    if generated_answer is None:
        return 0.0
 
    llm = ChatGoogleGenerativeAI(model=model, temperature=0)
    prompt = CORRECTNESS_PROMPT.format(question=question, golden=golden_answer, generated=generated_answer)
    response = extract_text(invoke_with_retry(llm, prompt)).strip()
 
    import re
    match = re.search(r"[01](\.\d+)?", response)
    return float(match.group()) if match else 0.5
 
 
def score_retrieval_relevance(expected_sources, retrieved_identifiers):
    if not expected_sources:
        return 1.0 if not retrieved_identifiers else None  # no expectation to check
    basenames = [os.path.basename(str(r)) for r in retrieved_identifiers]
    hits = sum(1 for exp in expected_sources if any(exp == b or exp in str(r) for b, r in zip(basenames, retrieved_identifiers)))
    return hits / len(expected_sources)
 
 
def run_eval(golden_qa_path, dense_index, sparse_index, out_path=None):
    with open(golden_qa_path) as f:
        golden_set = json.load(f)
 
    results = []
    for item in golden_set:
        result = generate_answer(item["question"], dense_index, sparse_index)
 
        if result.get("sources"):
            retrieved_identifiers = [s.get("source") or s.get("title", "") for s in result["sources"]]
        else:
            retrieved_identifiers = result.get("possible_sources", [])
 
        correctness = score_correctness(item["question"], item["expected_answer"], result.get("answer"))
        relevance = score_retrieval_relevance(item["expected_sources"], retrieved_identifiers)
        faithfulness = result.get("citation_report", {}).get("citation_coverage") if result.get("answered") else None
 
        results.append({
            "id": item["id"],
            "type": item["type"],
            "question": item["question"],
            "answered": result["answered"],
            "correctness": correctness,
            "retrieval_relevance": relevance,
            "faithfulness": faithfulness,
        })
 
    if out_path:
        with open(out_path, "w") as f:
            json.dump(results, f, indent=2)
 
    return results
 
 
def summarize(results):
    def avg(key):
        vals = [r[key] for r in results if r.get(key) is not None]
        return sum(vals) / len(vals) if vals else None
 
    return {
        "n": len(results),
        "avg_correctness": avg("correctness"),
        "avg_retrieval_relevance": avg("retrieval_relevance"),
        "avg_faithfulness": avg("faithfulness"),
        "answer_rate": sum(1 for r in results if r["answered"]) / len(results),
    }
 
 
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    all_chunks = load_all_chunks()
    dense_index = get_dense_index(all_chunks)
    sparse_index = SparseIndex(all_chunks)
 
    golden_path = os.path.join(_THIS_DIR, "golden_qa.json")
    results = run_eval(golden_path, dense_index, sparse_index, out_path=os.path.join(_THIS_DIR, "eval_results.json"))
 
    print(json.dumps(summarize(results), indent=2))