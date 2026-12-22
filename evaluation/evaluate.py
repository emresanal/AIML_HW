import json
import time
import csv
import numpy as np

from pathlib import Path
from src import pdf_parser, chunker, embedding, retriever, reranker

CHUNK_SIZE = 50
CHUNK_OVERLAP = 8

TOP_K_VALUES = [5]
RERANKING_VALUES = [True]
RERANK_CANDIDATE_VALUES = [5, 10, 15, 20, 30]

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURE_DIR = PROJECT_ROOT / "tests" / "fixtures"

DOCUMENTS = [
    "adxl314.pdf",
    "adxl375.pdf",
    "DS_stm32c011d6.pdf",
    "DS_stm32c031c4.pdf"
]


def load_questions() -> list[dict]:
    with open(FIXTURE_DIR / "questions.json", encoding="utf-8") as f:
        return json.load(f)


def load_documents() -> list[dict]:
    return [
        pdf_parser.parse_pdf(FIXTURE_DIR / filename)
        for filename in DOCUMENTS
    ]

def build_index(
    documents: list[dict],
    chunk_size: int,
    overlap: int
) -> tuple[list[dict], np.ndarray]:

    all_chunks = []

    for document in documents:
        chunks = chunker.chunk_document(
            document,
            chunk_size=chunk_size,
            overlap=overlap
        )

        all_chunks.extend(chunks)

    embeddings = embedding.embed_chunks(all_chunks)

    return all_chunks, embeddings

def evaluate_question(
    test_case: dict,
    chunks: list[dict],
    embeddings: np.ndarray,
    top_k: int,
    use_reranking: bool,
    rerank_candidates: int
) -> dict:

    candidate_count = (
        max(rerank_candidates, top_k)
        if use_reranking
        else top_k
    )

    start = time.perf_counter()

    results = retriever.retrieve(
        test_case["question"],
        chunks,
        embeddings,
        candidate_count
    )

    evidence = test_case["evidence"][0]

    candidate_hit = any(
        result["filename"] == evidence["filename"]
        and result["page_number"] in evidence["acceptable_pages"]
        for result in results
    )

    if use_reranking:
        results = reranker.rerank(
            test_case["question"],
            results,
            top_k
        )

    elapsed = time.perf_counter() - start

    rank = None

    for i, result in enumerate(results, start=1):
        evidence = test_case["evidence"][0]

        if (
            result["filename"] == evidence["filename"]
            and result["page_number"] in evidence["acceptable_pages"]
        ):
            rank = i
            break

    return {
        "question_id": test_case["id"],
        "language": test_case["language"],
        "category": test_case["category"],
        "top_k": top_k,
        "reranking": use_reranking,
        "hit": rank is not None,
        "rank": rank,
        "reciprocal_rank": 1 / rank if rank else 0,
        "latency_seconds": elapsed,
        "candidate_count": candidate_count,
        "candidate_hit": candidate_hit,
        "chunk_size": CHUNK_SIZE,
        "overlap": CHUNK_OVERLAP
    }

if __name__ == "__main__":

    questions = load_questions()
    documents = load_documents()

    questions = [
        q for q in questions
        if q["answerable"] and len(q["evidence"]) == 1
    ]

    chunks, embeddings = build_index(
        documents,
        chunk_size=CHUNK_SIZE,
        overlap=CHUNK_OVERLAP
    )

    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print(f"Embeddings: {embeddings.shape}")

    # Model warm-up
    embedding.embed_query("Warm-up query")
    reranker.rerank("Warm-up query", chunks[:1], 1)

    all_results = []

    for rerank_candidates in RERANK_CANDIDATE_VALUES:

        print(f"\nTesting: Candidates={rerank_candidates}")

        for top_k in TOP_K_VALUES:
            for use_reranking in RERANKING_VALUES:
                for question in questions:

                    result = evaluate_question(
                        question,
                        chunks,
                        embeddings,
                        top_k,
                        use_reranking,
                        rerank_candidates
                    )

                    all_results.append(result)
                    print(result)

    results_dir = PROJECT_ROOT / "evaluation" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    filename = (
        f"retrieval_cs{CHUNK_SIZE}"
        f"_ov{CHUNK_OVERLAP}"
        f"_candidate_sweep.csv"
    )

    with open(
        results_dir / filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(all_results[0].keys())
        )

        writer.writeheader()
        writer.writerows(all_results)