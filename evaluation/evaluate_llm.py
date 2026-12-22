import csv
import time

from src import retriever, reranker, rag_pipeline, llm
from evaluation.evaluate import (
    load_questions,
    load_documents,
    build_index,
    PROJECT_ROOT
)

# CONFIGURATIONS = [
#     {
#         "name": "baseline",
#         "chunk_size": 300,
#         "overlap": 50,
#         "top_k": 3,
#         "reranking": False
#     },
#     {
#         "name": "optimized",
#         "chunk_size": 50,
#         "overlap": 8,
#         "top_k": 5,
#         "reranking": True
#     }
# ]

CONFIGURATIONS = [
    {
        "name": "balanced",
        "chunk_size": 100,
        "overlap": 17,
        "top_k": 5,
        "reranking": False
    }
]

def evaluate_answer(
    test_case: dict,
    chunks,
    embeddings,
    configuration: dict
) -> dict:

    question = test_case["question"]
    top_k = configuration["top_k"]

    candidate_count = (
        max(10, top_k)
        if configuration["reranking"]
        else top_k
    )

    start = time.perf_counter()

    results = retriever.retrieve(
        question,
        chunks,
        embeddings,
        candidate_count
    )

    if configuration["reranking"]:
        results = reranker.rerank(
            question,
            results,
            top_k
        )

    context = rag_pipeline.build_context(results)

    retrieval_time = time.perf_counter() - start

    llm_start = time.perf_counter()

    answer = llm.generate_response(question, context)

    llm_time = time.perf_counter() - llm_start

    return {
        "question_id": test_case["id"],
        "configuration": configuration["name"],
        "question": question,
        "category": test_case["category"],
        "language": test_case["language"],
        "answerable": test_case["answerable"],
        "expected_answer": test_case["expected_answer"],
        "generated_answer": answer,
        "retrieved_context": context,
        "retrieval_seconds": retrieval_time,
        "llm_seconds": llm_time,
        "total_seconds": retrieval_time + llm_time,
        "correct": "",
        "citation_correct": "",
        "language_correct": ""
    }


def save_results(results: list[dict]):
    if not results:
        return

    results_dir = PROJECT_ROOT / "evaluation" / "llm_results"
    results_dir.mkdir(parents=True, exist_ok=True)

    with open(
        results_dir / "llm_evaluation_balanced.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

if __name__ == "__main__":

    documents = load_documents()
    questions = load_questions()

    all_results = []

    for configuration in CONFIGURATIONS:

        chunks, embeddings = build_index(
            documents,
            chunk_size=configuration["chunk_size"],
            overlap=configuration["overlap"]
        )

        if configuration["reranking"]:
            reranker.rerank("Warm-up query", chunks[:1], 1)

        print(f"\nTesting: {configuration['name']}")

        for question in questions:

            try:
                result = evaluate_answer(
                    question,
                    chunks,
                    embeddings,
                    configuration
                )

                all_results.append(result)
                save_results(all_results)
                print(result["question_id"])
                print(result["generated_answer"])

            except Exception as e:
                print(f"Failed: {question['id']}: {e}")
