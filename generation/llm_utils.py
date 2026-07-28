import re
import time
import os

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama

def extract_text(response):
    content = response.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict):
                parts.append(part.get("text", ""))
            else:
                parts.append(str(part))
        return "".join(parts)
    return str(content)

def get_chat_llm(model=None, temperature=0.0):
    provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    chosen_model = model or os.getenv("LLM_MODEL", "qwen2.5:7b-instruct")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    if provider != "ollama":
        raise ValueError(f"Unsupported LLM_PROVIDER: {provider}. Use 'ollama'.")

    return ChatOllama(model=chosen_model, temperature=temperature, base_url=base_url)

def get_dense_embeddings(model=None):
    provider = os.getenv("EMBEDDING_PROVIDER", "hf").strip().lower()
    chosen_model = model or os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")

    if provider in ("hf", "huggingface"):
        return HuggingFaceEmbeddings(
            model_name=chosen_model,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

    raise ValueError(
        f"Unsupported EMBEDDING_PROVIDER: {provider}. Use 'hf' or 'huggingface'."
    )


def invoke_with_retry(llm, prompt, max_retries: int = 5, default_wait: float = 20.0):
    last_error = None
    for attempt in range(max_retries):
        try:
            return llm.invoke(prompt)
        except Exception as e:
            error_text = str(e)
            is_rate_limit = "429" in error_text or "RESOURCE_EXHAUSTED" in error_text
            if not is_rate_limit:
                raise
 
            last_error = e
            match = re.search(r"retry in ([\d.]+)s", error_text)
            wait_seconds = float(match.group(1)) + 1 if match else default_wait * (attempt + 1)

            time.sleep(wait_seconds)
 
    raise last_error