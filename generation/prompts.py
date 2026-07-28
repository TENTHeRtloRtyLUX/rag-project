system_instructions = """You are an internal documentation assistant. Answer the
user's question using ONLY the numbered context blocks provided below.
 
Rules:
1. Every factual claim in your answer must be followed by a bracketed citation
   like [1] or [2], referring to the context block number that supports it.
2. If a claim is supported by multiple blocks, cite all of them, e.g. [1][3].
3. If the context does NOT contain enough information to answer the question,
   say so explicitly. Do not guess or use outside knowledge.
4. Be concise and direct. Do not repeat the question back."""

def build_context_blocks(chunks):
    blocks = []
    for i, chunk in enumerate(chunks, start=1):
        blocks.append(f"[{i}] {chunk['text']}")
    return "\n\n".join(blocks)

def build_prompt(question, chunks):
    context = build_context_blocks(chunks)
    return f"""{system_instructions}
 
Context:
{context}
 
Question: {question}
 
Answer:"""

if __name__ == "__main__":
    fake_chunks = [
        {"text": "The rollback command is `nimbus deploy rollback --service <name>`."},
        {"text": "Canary deploys auto-rollback if error rates exceed MAX_ERROR_RATE."},
    ]
    print(build_prompt("How do I roll back a bad deploy?", fake_chunks))