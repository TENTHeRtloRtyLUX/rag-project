import re
from langchain_google_genai import ChatGoogleGenerativeAI
from llm_utils import extract_text, invoke_with_retry
 
completeness_prompt = """You are checking whether an answer addresses all
parts of a question. Respond with ONLY a number from 0 to 1 (e.g. "0.8"),
no other text, representing what fraction of the question was addressed.
 
Question:
{question}
 
Answer:
{answer}
 
Completeness score (0 to 1):"""

def retrieval_confidence(reranked_chunks):
    if not reranked_chunks:
        return 0.0

    top_score = reranked_chunks[0].get("rerank_score", 0.0)
    return 1 / (1 + pow(2.71828, -top_score))

def completeness_score(question, answer, model="gemini-flash-lite-latest"):
    llm = ChatGoogleGenerativeAI(model=model, temperature=0)
    prompt = completeness_prompt.format(question=question, answer=answer)
    response = extract_text(invoke_with_retry(llm, prompt)).strip()

    match = re.search(r"[01](\.\d+)?", response)
    return float(match.group(0)) if match else 0.5

def composite_confidence(reranked_chunks, citation_report, question, answer):
    r_conf = retrieval_confidence(reranked_chunks)
    c_cov = citation_report["citation_coverage"]
    comp = completeness_score(question, answer)

    composite = (0.4 * r_conf) + (0.4 * c_cov) + (0.2 * comp)

    return {
        "retrieval_confidence": r_conf,
        "citation_coverage": c_cov,
        "completeness": comp,
        "composite_score": composite,
    }

if __name__ == "__main__":
    fake_chunks = [{"rerank_score": 2.8}, {"rerank_score": -0.2}]
    fake_citation_report = {"citation_coverage": 0.67}
 
    print("Retrieval confidence:", retrieval_confidence(fake_chunks))