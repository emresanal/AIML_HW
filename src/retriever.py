from pathlib import Path
import json
import numpy as np
from src import embedding

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXTRACT_CHUNK_DIR = PROJECT_ROOT / "data" / "extracted_chunks"
EMBEDDINGS_DIR = PROJECT_ROOT / "data" / "embeddings"

def load_index() -> tuple[list[dict], np.ndarray]:
    all_chunks = []
    all_embeddings = []

    for chunk_path in EXTRACT_CHUNK_DIR.glob("*_chunks.json"):
        filename = chunk_path.name.removesuffix("_chunks.json")

        with open(chunk_path, "r", encoding="utf-8") as f:
            document_chunks = json.load(f)

        document_embeddings = np.load(EMBEDDINGS_DIR / f"{filename}_embeddings.npy"
        )

        if len(document_chunks) != len(document_embeddings):
            raise ValueError(f"Chunk-embedding mismatch: {filename}")

        all_chunks.extend(document_chunks)
        all_embeddings.append(document_embeddings)

    if not all_embeddings:
        return [], np.empty((0, 384), dtype=np.float32)

    embedding_matrix = np.concatenate(all_embeddings, axis=0)

    return all_chunks, embedding_matrix

def retrieve(
    question: str,
    chunks: list[dict],
    embeddings: np.ndarray,
    top_k: int = 3
    ) -> list[dict]:

    if not chunks or top_k <= 0:
        return []

    query = embedding.embed_query(question)

    scores = embeddings @ query

    top_indices = np.argsort(scores)[::-1][:top_k]

    results = []

    for index in top_indices:
        result = chunks[index].copy()
        result["score"] = float(scores[index])

        results.append(result)

    return results