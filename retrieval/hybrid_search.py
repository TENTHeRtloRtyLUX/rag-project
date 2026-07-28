import os
import sys
 
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
sys.path.append(os.path.join(_THIS_DIR, "..", "indexing"))
 
from dotenv import load_dotenv
from dense_index import load_dense_index, build_dense_index
from sparse_index import SparseIndex
from loaders import load_directory
from chunking import chunk_document
from fusion import reciprocal_rank_fusion
from reranker import rerank

DATA_DIR = os.path.join(_THIS_DIR, "..", "data", "raw")
CHROMA_DIR = os.path.join(_THIS_DIR, "..", "indexing", "chroma_db")


def load_all_chunks():
    docs = load_directory(DATA_DIR)
    all_chunks = []
    for doc in docs:
        all_chunks.extend(chunk_document(doc, strategy="fixed_size"))
    return all_chunks

def get_dense_index(all_chunks):
    if os.path.exists(CHROMA_DIR):
        return load_dense_index(persist_directory=CHROMA_DIR)
    return build_dense_index(all_chunks, persist_directory=CHROMA_DIR)

def hybrid_search(query, dense_index, sparse_index, dense_k=10, sparse_k=10, fusion_k=20, final_k=5):
    dense_results = dense_index.similarity_search(query, k=dense_k)
    sparse_results = sparse_index.search(query, k=sparse_k)

    fused = reciprocal_rank_fusion(dense_results, sparse_results)
    top_fused = fused[:fusion_k]

    reranked = rerank(query, top_fused, top_n=final_k)
    return reranked

if __name__ == "__main__":
    load_dotenv()
 
    print("Loading chunks + indexes...")
    all_chunks = load_all_chunks()
    dense_index = get_dense_index(all_chunks)
    sparse_index = SparseIndex(all_chunks)
 
    query = "What do I do if the error rate spikes after a deploy?"
    print(f"\nQuery: {query}\n")
 
    results = hybrid_search(query, dense_index, sparse_index)
    for r in results:
        print(f"[rerank={r['rerank_score']:.3f}] {r['text'][:100]!r}")