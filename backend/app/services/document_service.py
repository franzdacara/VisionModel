from __future__ import annotations

from pathlib import Path
from typing import Literal

try:
    import fitz  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    fitz = None

try:
    from PIL import Image  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    Image = None

try:
    import pytesseract  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    pytesseract = None


DocumentType = Literal["pdf", "image"]

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}


def detect_document_type(filename: str, content_type: str | None) -> DocumentType:
    suffix = Path(filename).suffix.lower()
    normalized_content_type = (content_type or "").lower()

    if suffix == ".pdf" or normalized_content_type == "application/pdf":
        return "pdf"

    if suffix in IMAGE_EXTENSIONS or normalized_content_type.startswith("image/"):
        return "image"

    raise ValueError("Unsupported document type. Upload a PDF or an image file.")


def extract_text_from_document(file_path: Path, document_type: DocumentType) -> tuple[str, str]:
    if document_type == "pdf":
        return _extract_text_from_pdf(file_path)

    return _extract_text_from_image(file_path)


def _extract_text_from_pdf(file_path: Path) -> tuple[str, str]:
    if fitz is None:
        raise RuntimeError("PDF support requires PyMuPDF. Install the backend dependencies first.")

    document = fitz.open(file_path)
    extracted_pages: list[str] = []

    for page in document:
        page_text = page.get_text("text").strip()
        if page_text:
            extracted_pages.append(page_text)

    text = "\n\n".join(extracted_pages).strip()
    if text:
        return text, "pdf_text"

    if pytesseract is None or Image is None:
        raise RuntimeError("The PDF did not contain selectable text and OCR dependencies are missing.")

    ocr_pages: list[str] = []
    for page in document:
        pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        image = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)
        ocr_text = pytesseract.image_to_string(image).strip()
        if ocr_text:
            ocr_pages.append(ocr_text)

    ocr_text = "\n\n".join(ocr_pages).strip()
    if not ocr_text:
        raise RuntimeError("Could not extract text from the PDF.")

    return ocr_text, "pdf_ocr"


def _extract_text_from_image(file_path: Path) -> tuple[str, str]:
    if pytesseract is None or Image is None:
        raise RuntimeError("Image OCR requires Pillow and pytesseract. Install the backend dependencies first.")

    with Image.open(file_path) as image:
        text = pytesseract.image_to_string(image).strip()

    if not text:
        raise RuntimeError("Could not extract text from the image.")

    return text, "image_ocr"