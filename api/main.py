import os
import sys
 
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
sys.path.append(os.path.join(_THIS_DIR, "..", "indexing"))
sys.path.append(os.path.join(_THIS_DIR, "..", "retrieval"))
sys.path.append(os.path.join(_THIS_DIR, "..", "generation"))
 
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
 
load_dotenv()
 
from hybrid_search import load_all_chunks, get_dense_index, DATA_DIR
from sparse_index import SparseIndex
from generate import generate_answer
from loaders import load_directory, load_document
from chunking import chunk_document

app = FastAPI(title="Nimbus Internal Docs RAG", version="0.1.0")

_state = {"dense_index": None, "sparse_index": None, "all_chunks": None}

@app.on_event("startup")
def startup():
    all_chunks = load_all_chunks()
    _state["all_chunks"] = all_chunks
    _state["dense_index"] = get_dense_index(all_chunks)
    _state["sparse_index"] = SparseIndex(all_chunks)

class AskRequest(BaseModel):
    question: str

class AskResponse(BaseModel):
    question: str
    answered: bool
    answer: str | None = None
    reason: str | None = None
    sources: list | None = None
    confidence: dict | None = None

@app.post("/v1/ask", response_model=AskResponse)
def ask(request: AskRequest):
    if not _state["dense_index"]:
        raise HTTPException(status_code=503, detail="Service not ready. Indexes are still loading.")

    result = generate_answer(request.question, _state["dense_index"], _state["sparse_index"])
    return AskResponse(**result)

@app.get("/v1/documents")
def list_documents():
    docs = load_directory(DATA_DIR)
    return [{"title": doc["title"], "format": doc["format"]} for doc in docs]

class IngestResponse(BaseModel):
    added_chunks: int
    total_chunks: int

@app.post("/v1/ingest", response_model=IngestResponse)
def ingest(filepath):
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"File not found: {filepath}")

    new_docs = load_document(filepath)
    new_chunks = []
    for doc in new_docs:
        new_chunks.extend(chunk_document(doc, strategy="fixed_size"))

    _state["dense_index"].add_documents([
        __import__("langchain_core.documents", fromlist=["Document"]).Document(
            page_content=c["text"], metadata={k: v for k, v in c.items() if k != "text"}
        ) for c in new_chunks
    ])
    _state["all_chunks"].extend(new_chunks)
    _state["sparse_index"] = SparseIndex(_state["all_chunks"])

    return IngestResponse(added_chunks=len(new_chunks), total_chunks=len(_state["all_chunks"]))