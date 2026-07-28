import re
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from llm_utils import extract_text, invoke_with_retry
 
citation_pattern = re.compile(r"\[(\d+)\]")
 
verify_prompt = """You are checking whether a claim is actually supported by a
source passage. Respond with ONLY "yes" or "no" -- no other text.
 
Source passage:
{source}
 
Claim:
{claim}
 
Is the claim supported by the source passage?"""

def extract_claims_with_citations(answer):
    sentences = re.split(r'(?<=[.!?])\s+', answer)
    claims = []
    for s in sentences:
        if not s:
            continue
        citation_numbers = [int(n) for n in citation_pattern.findall(s)]
        clean_text = citation_pattern.sub("", s).strip()
        claims.append({"text": clean_text, "citations": citation_numbers})
    return claims

def verify_citation(claim, source, model="gemini-flash-lite-latest"):
    llm = ChatGoogleGenerativeAI(model=model, temperature=0)
    prompt = verify_prompt.format(source=source, claim=claim)
    response = extract_text(invoke_with_retry(llm, prompt)).strip().lower()
    return response.startswith("yes")

def verify_all_citations(answer, chunks):
    claims = extract_claims_with_citations(answer)
    report = []

    cited_claims = [c for c in claims if c["citations"]]
    verified_count = 0

    for claim in cited_claims:
        supported = False
        for citation_num in claim["citations"]:
            idx = citation_num - 1
            if 0 <= idx < len(chunks):
                if verify_citation(claim["text"], chunks[idx]["text"]):
                    supported = True
                    break
        if supported:
            verified_count += 1
        report.append({**claim, "verified": supported})

    coverage = verified_count / len(cited_claims) if cited_claims else 0.0

    return {"claims": report, "total_claims": len(claims), "cited_claims": len(cited_claims), "verified_claims": verified_count, "citation_coverage": coverage}

if __name__ == "__main__":
    fake_chunks = [
        {"text": "The rollback command is `nimbus deploy rollback --service <name>`."},
        {"text": "Canary deploys auto-rollback if error rates exceed MAX_ERROR_RATE."},
    ]
    fake_answer = "You can manually roll back using nimbus deploy rollback [1]. Canaries also auto-rollback on high error rates [2]. The moon is made of cheese [1]."
 
    result = verify_all_citations(fake_answer, fake_chunks)
    print(json.dumps(result, indent=2))