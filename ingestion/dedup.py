import numpy as np
import os
from embedding_utils import get_local_embedding_model
from loaders import load_directory
from chunking import chunk_document

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(_THIS_DIR, "..", "data", "raw")

def normalize(vectors):
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1e-10
    return vectors / norms

def deduplicate_chunks(chunks, similarity_threshold=0.95):
    if not chunks:
        return [], []

    model = get_local_embedding_model()
    texts = [c["text"] for c in chunks]
    embeddings = normalize(np.array(model.encode(texts)))

    kept_chunks = []
    kept_embeddings = []
    duplicates = []

    for chunk, embedding in zip(chunks, embeddings):
        if kept_embeddings:
            sims = np.array(kept_embeddings) @ embedding
            best_match_idx = int(np.argmax(sims))
            best_sim = float(sims[best_match_idx])
        else:
            best_sim = -1.0
            best_match_idx = None

        if best_sim < similarity_threshold:
            kept_chunks.append(chunk)
            kept_embeddings.append(embedding)
        else:
            duplicates.append({"dropped_chunk": chunk, "matched_chunk": kept_chunks[best_match_idx], "similarity": best_sim,})

    return kept_chunks, duplicates

if __name__ == "__main__":
    docs = load_directory(DATA_DIR)
    all_chunks = []

    for doc in docs:
        all_chunks.extend(chunk_document(doc, strategy="fixed_size"))

    # Dup one chunk to test deduplication
    all_chunks.append(dict(all_chunks[0]))

    kept, dupes = deduplicate_chunks(all_chunks)
