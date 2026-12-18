from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parent.parent
UPLOAD_DIR = PROJECT_ROOT / "data" / "uploaded"
EXTRACT_DIR = PROJECT_ROOT / "data" / "extracted"

def save_document(filename: str, content: bytes) -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    file_path = UPLOAD_DIR / Path(filename).name
    file_path.write_bytes(content)

    return file_path

def save_extracted_data(data: dict) -> Path:
    filename = Path(data["filename"]).stem
    file_path = EXTRACT_DIR / f"{filename}_ext.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    return file_path