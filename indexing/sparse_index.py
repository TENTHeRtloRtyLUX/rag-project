import re
import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
DATA_DIR = os.path.join(_THIS_DIR, "..", "data", "raw")

from rank_bm25 import BM25Okapi
from loaders import load_directory
from chunking import chunk_document

def tokenize(text):
    return re.findall(r"\w+", text.lower())

class SparseIndex:
    def __init__(self, chunks):
        self.chunks = chunks
        self.tokenized_corpus = [tokenize(chunk["text"]) for chunk in chunks]
        self.bm25 = BM25Okapi(self.tokenized_corpus)

    def search(self, query, k=10):
        tokenized_query = tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)

        ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [(self.chunks[i], float(scores[i])) for i in ranked_indices[:k]]

if __name__ == "__main__":
    docs = load_directory(DATA_DIR)
    all_chunks = []
    for doc in docs:
        all_chunks.extend(chunk_document(doc, strategy="fixed_size"))

    index = SparseIndex(all_chunks)
    results = index.search("MAX_ERROR_RATE", k=3)