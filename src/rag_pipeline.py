from src import retriever, llm

TOP_K = 3


def build_context(results: list[dict]) -> str:
    ...


def answer_question(question: str, top_k: int = TOP_K) -> str:
    ...