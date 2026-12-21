from pathlib import Path
from src import document_manager, pdf_parser, image_parser, chunker, embedding


def ingest_document(filename: str, content: bytes) -> Path:

    file_path = document_manager.save_document(filename, content)

    extension = file_path.suffix.lower()

    # Parse document
    if extension == ".pdf":
        parsed_document = pdf_parser.parse_pdf(file_path)

    elif extension in [".jpg", ".jpeg", ".png"]:
        parsed_document = image_parser.parse_image(file_path)

    else:
        raise ValueError(f"Unsupported file type: {extension}")

    # Save extracted data
    document_manager.save_extracted_data(file_path.name, parsed_document)

    # Chunking
    chunks = chunker.chunk_document(parsed_document)
    document_manager.save_chunks(file_path.name, chunks)

    # Embedding
    embeddings = embedding.embed_chunks(chunks)
    document_manager.save_embeddings(file_path.name, embeddings)

    return file_path