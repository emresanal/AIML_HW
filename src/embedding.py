from sentence_transformers import SentenceTransformer
import numpy as np

MODEL_NAME = "intfloat/multilingual-e5-small"

model = SentenceTransformer(MODEL_NAME, device="cpu")

def embed_chunks(chunks: list[dict]) -> np.ndarray:
    texts = ["passage: " + chunk["text"] for chunk in chunks]

    embeddings = model.encode(texts, normalize_embeddings=True)

    return embeddings

def embed_query(query: str) -> np.ndarray:
    text = "query: " + query

    embedding = model.encode(text, normalize_embeddings = True)

    return embedding