import os
import sys
 
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_THIS_DIR, "..", "ingestion"))
DATA_DIR = os.path.join(_THIS_DIR, "..", "data", "raw")
 
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from dotenv import load_dotenv
from loaders import load_directory
from chunking import chunk_document
 
EMBEDDING_MODEL = "gemini-embedding-2-preview"
 
 
def to_langchain_docs(chunks):
    docs = []
    for chunk in chunks:
        metadata = {
            "source": chunk["source"],
            "title": chunk["title"],
            "format": chunk["format"],
            "page_number": chunk.get("page_number"),
            "chunk_index": chunk["chunk_index"],
            "strategy": chunk["strategy"],
        }
        docs.append(Document(page_content=chunk["text"], metadata=metadata))
    return docs
 
 
_DEFAULT_PERSIST_DIR = os.path.join(_THIS_DIR, "chroma_db")
 
 
def build_dense_index(chunks, collection_name="hybrid-rag-dense", persist_directory=None):
    persist_directory = persist_directory or _DEFAULT_PERSIST_DIR
    docs = to_langchain_docs(chunks)
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
 
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        collection_name=collection_name,
        persist_directory=persist_directory,
    )
    return vectorstore
 
 
def load_dense_index(collection_name="hybrid-rag-dense", persist_directory=None):
    persist_directory = persist_directory or _DEFAULT_PERSIST_DIR
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
    return Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=persist_directory,
    )
 
 
if __name__ == "__main__":
    load_dotenv()
    persist_dir = os.path.join(_THIS_DIR, "chroma_db")
 
    if os.path.exists(persist_dir):
        vectorstore = load_dense_index(persist_directory=persist_dir)
    else:
        docs = load_directory(DATA_DIR)
        all_chunks = []
        for doc in docs:
            all_chunks.extend(chunk_document(doc, strategy="fixed_size"))
        vectorstore = build_dense_index(all_chunks, persist_directory=persist_dir)
 
    results = vectorstore.similarity_search("How do I roll back a bad deploy?", k=3)