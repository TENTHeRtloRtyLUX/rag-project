from sentence_transformers import SentenceTransformer

model = None
 
def get_local_embedding_model():
    global model
    if model is None:
        model = SentenceTransformer("all-MiniLM-L6-v2")
    return model