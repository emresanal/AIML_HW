from pathlib import Path
from PIL import Image
from src import ocr

def parse_image(file_path: Path) -> dict:
    with Image.open(file_path) as image:
        text = ocr.extract_text(image.convert("RGB"))
        data = {
                "filename": file_path.name,
                "file_type": file_path.suffix.lower().lstrip("."),
                "page_count": 1,
                "pages": []
                }
        data["pages"].append({
            "page_number": 1,
            "extraction_method": "ocr",
            "text": text
        })

    return data