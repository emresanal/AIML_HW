import pymupdf
from pathlib import Path
from PIL import Image
from src import ocr
from typing import cast

def parse_pdf(file_path: Path) -> dict:
    with pymupdf.open(file_path) as document:
        data = {
            "filename": file_path.name,
            "file_type": file_path.suffix.lower().lstrip("."),
            "page_count": document.page_count,
            "pages": []
            }
        
        for page_no, page in enumerate(document, start=1):
            text = cast(str, page.get_text("text"))

            if not isinstance(text, str):
                raise TypeError("PDF extraction did not return a string.")

            if not text.strip():
                # OCR extraction
                pixmap = page.get_pixmap(dpi=300)
                image = Image.frombytes(
                    "RGB",
                    (pixmap.width, pixmap.height),
                    pixmap.samples
                )

                text = ocr.extract_text(image)
                extraction_method = "ocr"

            else:
                extraction_method = "native"

            data["pages"].append({
                "page_number": page_no,
                "extraction_method": extraction_method,
                "text": text
            })

    return data