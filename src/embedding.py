from sentence_transformers import SentenceTransformer
import numpy as np

MODEL_NAME = "intfloat/multilingual-e5-small"

model = None


def get_model():
    global model

    if model is None:
        model = SentenceTransformer(MODEL_NAME, device="cpu")

    return model

def embed_chunks(chunks: list[dict]) -> np.ndarray:
    texts = ["passage: " + chunk["text"] for chunk in chunks]

    embeddings = get_model().encode(
        texts,
        normalize_embeddings=True
    )

    return embeddings

def embed_query(query: str) -> np.ndarray:
    text = "query: " + query

    embedding = get_model().encode(
        text,
        normalize_embeddings=True
    )

    return embedding