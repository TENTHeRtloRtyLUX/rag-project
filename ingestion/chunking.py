import re
import numpy as np
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from embedding_utils import get_local_embedding_model
from loaders import load_directory

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(_THIS_DIR, "..", "data", "raw")


def wrap_chunks(chunks_text, doc, strategy):
    return [
        {"text": text, "source": doc["source"], "title": doc["title"], "format": doc["format"], "page_number": doc.get("page_number"), "chunk_index": i, "strategy": strategy} 
        for i, text in enumerate(chunks_text)]

def fixed_size_chunking(doc, chunk_size=1000, chunk_overlap=200):
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks_text = splitter.split_text(doc["text"])
    return wrap_chunks(chunks_text, doc, strategy="fixed_size")

HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)

def structure_aware_chunking(doc, max_section_size=1000, chunk_overlap=100):
    text = doc["text"]

    if doc["format"] not in ("markdown", "html"):
        return fixed_size_chunking(doc, max_section_size, chunk_overlap)

    matches = list(HEADING_PATTERN.finditer(text))
    if not matches:
        return fixed_size_chunking(doc, max_section_size, chunk_overlap)

    sections = []
    for i, match in enumerate(matches):
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections.append(text[start:end].strip())

    sub_splitter = RecursiveCharacterTextSplitter(chunk_size=max_section_size, chunk_overlap=chunk_overlap)
    chunks_text = []
    for section in sections:
        if len(section) > max_section_size:
            chunks_text.extend(sub_splitter.split_text(section))
        else:
            chunks_text.append(section)

    return wrap_chunks(chunks_text, doc, strategy="structure_aware")

def split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if s]

def semantic_chunking(doc, similarity_threshold=0.5, max_chunk_size=1500):
    sentences = split_sentences(doc["text"])
    if len(sentences) <= 1:
        return wrap_chunks([doc["text"]], doc, strategy="semantic")

    model = get_local_embedding_model()
    embeddings = model.encode(sentences)

    def cosine_sim(a, b):
        return np.dot(a, b)/ (np.linalg.norm(a) * np.linalg.norm(b))

    chunks_text = []
    cur_chunk = [sentences[0]]
    cur_len = len(sentences[0])

    for i in range(1, len(sentences)):
        sim = cosine_sim(embeddings[i - 1], embeddings[i])
        sentence = sentences[i]

        if sim < similarity_threshold or cur_len + len(sentence) > max_chunk_size:
            chunks_text.append(" ".join(cur_chunk))
            cur_chunk = [sentence]
            cur_len = len(sentence)
        else:
            cur_chunk.append(sentence)
            cur_len += len(sentence)

    if cur_chunk:
        chunks_text.append(" ".join(cur_chunk))

    return wrap_chunks(chunks_text, doc, strategy="semantic")

STRATEGIES = {"fixed_size": fixed_size_chunking, "structure_aware": structure_aware_chunking, "semantic": semantic_chunking,}

def chunk_document(doc, strategy="fixed_size", **kwargs):
    if strategy not in STRATEGIES:
        raise ValueError(f"Unsupported chunking strategy: {strategy}")
    return STRATEGIES[strategy](doc, **kwargs)

if __name__ == "__main__":
    docs = load_directory(DATA_DIR)
    doc = docs[0]

    for strategy in STRATEGIES:
        chunks = chunk_document(doc, strategy=strategy)