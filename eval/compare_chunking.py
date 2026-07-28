import os
import sys
import shutil
import json
 
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
sys.path.append(os.path.join(_THIS_DIR, "..", "indexing"))
sys.path.append(os.path.join(_THIS_DIR, "..", "generation"))
sys.path.append(os.path.join(_THIS_DIR, "..", "retrieval"))
 
from dotenv import load_dotenv
from loaders import load_directory
from chunking import chunk_document, STRATEGIES
from dense_index import build_dense_index
from sparse_index import SparseIndex
from metrics import run_eval, summarize

DATA_DIR = os.path.join(_THIS_DIR, "..", "data", "raw")
GOLDEN_PATH = os.path.join(_THIS_DIR, "golden_qa.json")

def build_chunks_for_strategy(strategy):
    docs = load_directory(DATA_DIR)
    all_chunks = []
    for doc in docs:
        all_chunks.extend(chunk_document(doc, strategy=strategy))
    return all_chunks

def compare_all_strategies():
    load_dotenv()
    comparison = {}

    for strategy in STRATEGIES:
        chunks = build_chunks_for_strategy(strategy)

        persist_dir = os.path.join(_THIS_DIR, f"chroma_db_{strategy}")
        if os.path.exists(persist_dir):
            shutil.rmtree(persist_dir)

        dense_index = build_dense_index(chunks, collection_name=f"eval-{strategy}", persist_directory=persist_dir)
        sparse_index = SparseIndex(chunks)

        results = run_eval(GOLDEN_PATH, dense_index, sparse_index)
        summary = summarize(results)
        summary["chunk_count"] = len(chunks)
        comparison[strategy] = summary

        print(json.dumps(summary, indent=2))

    return comparison

if __name__ == "__main__":
    comparison = compare_all_strategies()

    out_path = os.path.join(_THIS_DIR, "chunking_comparison.json")
    with open(out_path, "w") as f:
        json.dump(comparison, f, indent=2)