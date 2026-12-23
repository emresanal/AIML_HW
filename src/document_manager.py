from pathlib import Path
import json
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
UPLOAD_DIR = PROJECT_ROOT / "data" / "uploaded"
EXTRACT_DIR = PROJECT_ROOT / "data" / "extracted"
EXTRACT_CHUNK_DIR = PROJECT_ROOT / "data" / "extracted_chunks"
EMBEDDINGS_DIR = PROJECT_ROOT / "data" / "embeddings"

def save_document(filename: str, content: bytes) -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    file_path = UPLOAD_DIR / Path(filename).name
    file_path.write_bytes(content)

    return file_path

def save_extracted_data(filename: str, data: dict) -> Path:
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    filename = Path(filename).name
    file_path = EXTRACT_DIR / f"{filename}_ext.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    return file_path


def save_chunks(filename: str, chunks: list[dict]) -> Path:
    EXTRACT_CHUNK_DIR.mkdir(parents=True, exist_ok=True)

    filename = Path(filename).name
    file_path = EXTRACT_CHUNK_DIR / f"{filename}_chunks.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=4)

    return file_path

def save_embeddings(filename: str, embeds: np.ndarray) -> Path:
    EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)

    filename = Path(filename).name
    file_path = EMBEDDINGS_DIR / f"{filename}_embeddings.npy"

    np.save(file_path, embeds)

    return file_path

def delete_all_documents() -> None:
    directories = [
        UPLOAD_DIR,
        EXTRACT_DIR,
        EXTRACT_CHUNK_DIR,
        EMBEDDINGS_DIR
    ]

    for directory in directories:
        if directory.exists():
            for file_path in directory.iterdir():
                if file_path.is_file() and file_path.name != ".gitkeep":
                    file_path.unlink()