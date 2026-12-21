from pathlib import Path
from PIL import Image
import easyocr
import numpy as np
import time

reader = None


def get_reader():
    global reader

    if reader is None:
        start = time.perf_counter()

        reader = easyocr.Reader(["tr", "en"], gpu=False)

        elapsed = time.perf_counter() - start

        print(f"OCR initialization time: {elapsed:.3f} seconds")

    return reader


def extract_text(image: Image.Image) -> str:
    image_array = np.array(image.convert("RGB"))

    results = get_reader().readtext(
        image_array,
        detail=0
    )

    return "\n".join(results)


if __name__ == "__main__":
    image_path = Path("tests/fixtures/sample_text.png")

    with Image.open(image_path) as image:

        start = time.perf_counter()

        text = extract_text(image)

        elapsed = time.perf_counter() - start

    print("Extracted text (en):")
    print(text)

    print(f"OCR processing time: {elapsed:.3f} seconds")

    image_path = Path("tests/fixtures/sample_text_tr.png")
    
    with Image.open(image_path) as image:

        start = time.perf_counter()

        text = extract_text(image)

        elapsed = time.perf_counter() - start

    print("Extracted text (tr):")
    print(text)

    print(f"OCR processing time: {elapsed:.3f} seconds")