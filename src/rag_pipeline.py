from src import retriever, llm

TOP_K = 3


def build_context(results: list[dict]) -> str:
    context = ""

    for result in results:
        context += (
            f"[Source: {result['filename']}, Page {result['page_number']}]\n"
            f"{result['text']}\n\n"
        )

    return context.strip()


def answer_question(question: str, top_k: int = TOP_K) -> str:

    # 1. Load existing chunks and embeddings
    chunks, embeddings = retriever.load_index()

    # 2. Retrieve relevant chunks
    results = retriever.retrieve(
        question,
        chunks,
        embeddings,
        top_k
    )

    # 3. Check if any results are available
    if not results:
        return "No relevant document content found."

    # 4. Construct context from retrieved chunks
    context = build_context(results)

    # 5. Generate answer
    response = llm.generate_response(question, context)

    return response