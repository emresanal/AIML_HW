import pymupdf
from pathlib import Path
from PIL import Image
from src import ocr

def parse_pdf(file_path: Path) -> dict:
    with pymupdf.open(file_path) as document:
        data = {
            "filename": file_path.name,
            "file_type": file_path.suffix.lower().lstrip("."),
            "page_count": document.page_count,
            "pages": []
            }
        
        for page in document:
            text = page.get_text()

            if not text.strip():
                # OCR extraction
                pixmap = page.get_pixmap(dpi=300)
                image = Image.frombytes("RGB",(pixmap.width, pixmap.height), pixmap.samples)
                text = ocr.extract_text(image)
                extraction_method = "ocr"
            else:
                extraction_method = "native"

            page_no = page.number + 1
            data["pages"].append({
                "page_number": page_no,
                "extraction_method": extraction_method,
                "text": text
            })

    return data