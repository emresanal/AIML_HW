from sentence_transformers import CrossEncoder
from src import config
import numpy as np

MODEL_NAME = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"

model = None


def get_model():
    global model

    if model is None:
        model = CrossEncoder(
            config.RERANKER_MODEL,
            device=config.DEVICE
        )

    return model


def rerank(
    question: str,
    results: list[dict],
    top_k: int = config.TOP_K
) -> list[dict]:

    if not results or top_k <= 0:
        return []

    pairs = [
        (question, chunk["text"])
        for chunk in results
    ]

    scores = get_model().predict(pairs)

    top_indices = np.argsort(scores)[::-1][:top_k]

    reranked_chunks = []

    for index in top_indices:
        chunk = results[index].copy()
        chunk["rerank_score"] = float(scores[index])

        reranked_chunks.append(chunk)

    return reranked_chunks

if __name__ == "__main__":
    results = [
        {
            "text": "Cihazın nominal çalışma gerilimi 24 V'tur.",
            "score": 0.91
        },
        {
            "text": "Cihazın maksimum çalışma gerilimi 28 V'tur.",
            "score": 0.88
        },
        {
            "text": "Cihazın çalışma sıcaklığı -20 ile 70°C arasındadır.",
            "score": 0.82
        }
    ]

    ranked = rerank(
        "Cihazın maksimum çalışma gerilimi nedir?",
        results
    )

    for chunk in ranked:
        print(chunk)