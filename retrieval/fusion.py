import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
sys.path.append(os.path.join(_THIS_DIR, "..", "indexing"))

def chunk_key(chunk_like):
    if hasattr(chunk_like, "page_content"):
        source = chunk_like.metadata.get("source")
        chunk_index = chunk_like.metadata.get("chunk_index")
    else:
        source = chunk_like.get("source")
        chunk_index = chunk_like.get("chunk_index")
    return f"{source}:{chunk_index}"

def chunk_metadata(chunk_like):
    """Extract the fields downstream code (citations, source display) needs."""
    if hasattr(chunk_like, "page_content"):
        return {
            "text": chunk_like.page_content,
            "title": chunk_like.metadata.get("title"),
            "source": chunk_like.metadata.get("source"),
        }
    return {
        "text": chunk_like["text"],
        "title": chunk_like.get("title"),
        "source": chunk_like.get("source"),
    }

def reciprocal_rank_fusion(dense_results, sparse_results, k=60, weight_dense=0.5, weight_sparse=0.5):
    fused_scores = {}
    chunk_lookup = {}

    for rank, doc in enumerate(dense_results):
        key = chunk_key(doc)
        chunk_lookup[key] = chunk_lookup.get(key, chunk_metadata(doc))
        fused_scores[key] = fused_scores.get(key, 0.0) + weight_dense * (1.0 / (rank + k))

    for rank, (chunk, score) in enumerate(sparse_results):
        key = chunk_key(chunk)
        chunk_lookup[key] = chunk_lookup.get(key, chunk_metadata(chunk))
        fused_scores[key] = fused_scores.get(key, 0.0) + weight_sparse * (1.0 / (rank + k))

    ranked_keys = sorted(fused_scores.keys(), key=lambda k: fused_scores[k], reverse=True)
    return [
        {"key": key, "text": chunk_lookup[key]["text"], "title": chunk_lookup[key]["title"],
         "source": chunk_lookup[key]["source"], "score": fused_scores[key]}
        for key in ranked_keys
    ]