from sentence_transformers import CrossEncoder

reranker_model = None

def get_reranker():
    global reranker_model
    if reranker_model is None:
        reranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return reranker_model

def rerank(query, candidates, top_n=5):
    if not candidates:
        return []

    model = get_reranker()
    pairs = [(query, c["text"]) for c in candidates]
    scores = model.predict(pairs)

    for candidate, score in zip(candidates, scores):
        candidate["rerank_score"] = float(score)

    reranked = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
    return reranked[:top_n]

if __name__ == "__main__":
    query = "how do I roll back a bad deploy?"
    fake_candidates = [
        {"text": "The rollback command is `nimbus deploy rollback --service <name>`."},
        {"text": "New engineers should set up their laptop with the onboarding script."},
        {"text": "Canary deploys auto-rollback if error rates exceed MAX_ERROR_RATE."},
    ]

    results = rerank(query, fake_candidates, top_n=3)