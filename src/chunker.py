from src import config


def chunk_document(
    document: dict,
    chunk_size: int = config.CHUNK_SIZE,
    overlap: int = config.CHUNK_OVERLAP
) -> list[dict]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be between 0 and chunk_size - 1.")

    chunks = []
    
    for page in document["pages"]:
        chunk_no = 0
        page_no = page["page_number"]
        text = page["text"]
        words = text.split()
        stride = chunk_size - overlap

        for start in range(0, len(words), stride):
            chunk_words = words[start:start + chunk_size]
            chunk_text = " ".join(chunk_words)

            chunks.append({
                "chunk_id": f"{document['filename']}_{page_no}_{chunk_no}",
                "filename": document["filename"],
                "page_number": page_no,
                "chunk_index": chunk_no,
                "text": chunk_text
            })

            chunk_no += 1

            if start + chunk_size >= len(words):
                break

    return chunks
