import os
import sys
import json
 
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "retrieval"))
sys.path.append(os.path.join(_THIS_DIR, "..", "indexing"))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
 
from langchain_google_genai import ChatGoogleGenerativeAI
from prompts import build_prompt
from citations import verify_all_citations
from confidence import composite_confidence
from hybrid_search import hybrid_search, load_all_chunks, get_dense_index
from sparse_index import SparseIndex
from dotenv import load_dotenv
from llm_utils import extract_text, invoke_with_retry
 
confidence_threshold = 0.35

def generate_answer(question, dense_index, sparse_index, model="gemini-flash-lite-latest"):
    reranked_chunks = hybrid_search(question, dense_index, sparse_index)

    if not reranked_chunks:
        return cant_answer(question, [], reason="No relevant documents were found.")

    prompt = build_prompt(question, reranked_chunks)
    llm = ChatGoogleGenerativeAI(model=model, temperature=0)
    answer = extract_text(invoke_with_retry(llm, prompt))

    citation_report = verify_all_citations(answer, reranked_chunks)
    confidence = composite_confidence(reranked_chunks, citation_report, question, answer)

    if confidence["composite_score"] < confidence_threshold:
        return cant_answer(question, reranked_chunks, reason="Retrieved context did not confidently support a complete, well-cited answer.", confidence=confidence,)

    return {
        "question": question,
        "answer": answer,
        "sources": [
            {"index": i + 1, "title": c.get("title"), "source": c.get("source"), "text_preview": c["text"][:150]}
            for i, c in enumerate(reranked_chunks)
        ],
        "citation_report": citation_report,
        "confidence": confidence,
        "answered": True,
    }

def cant_answer(question, reranked_chunks, reason, confidence=None):
    return {
        "question": question,
        "answer": None,
        "reason": reason,
        "possible_sources": [c.get("title") for c in reranked_chunks],
        "confidence": confidence,
        "answered": False,
    }

if __name__ == "__main__":
    load_dotenv()

    all_chunks = load_all_chunks()
    dense_index = get_dense_index(all_chunks)
    sparse_index = SparseIndex(all_chunks)

    result = generate_answer("What do I do if the error rate spikes after a deploy?", dense_index, sparse_index)

    print(json.dumps(result, indent=2))

