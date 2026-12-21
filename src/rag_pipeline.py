from src import retriever, llm, reranker, config


def build_context(results: list[dict]) -> str:
    context = ""

    for result in results:
        context += (
            f"[Source: {result['filename']}, Page {result['page_number']}]\n"
            f"{result['text']}\n\n"
        )

    return context.strip()


def answer_question(
    question: str,
    top_k: int = config.TOP_K,
    use_reranking: bool = config.USE_RERANKING,
    rerank_candidates: int = config.RERANK_CANDIDATES
) -> str:

    chunks, embeddings = retriever.load_index()

    candidate_count = (
        max(rerank_candidates, top_k)
        if use_reranking
        else top_k
    )

    chunks, embeddings = retriever.load_index()

    candidate_count = max(10, top_k) if use_reranking else top_k

    results = retriever.retrieve(
        question,
        chunks,
        embeddings,
        candidate_count
    )

    if not results:
        return "No relevant document content found."

    if use_reranking:
        results = reranker.rerank(
            question,
            results,
            top_k
        )

    context = build_context(results)

    print("\n========== DEBUG ==========")
    print(f"Question: {question}")

    for result in results:
        print(
            f"File: {result['filename']} | "
            f"Page: {result['page_number']} | "
            f"Score: {result.get('score')} | "
            f"Rerank Score: {result.get('rerank_score')}"
        )

    print(f"\nContext:\n{context}")
    print("===========================\n")

    return llm.generate_response(question, context)