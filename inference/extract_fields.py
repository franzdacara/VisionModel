from __future__ import annotations

from pathlib import Path
from typing import Any

from backend.app.services.document_service import detect_document_type, extract_text_from_document
from backend.app.services.invoice_parser import parse_invoice_text


def extract_invoice_json(file_path: str | Path, content_type: str | None = None) -> dict[str, Any]:
	path = Path(file_path)
	document_type = detect_document_type(path.name, content_type)
	text, extraction_method = extract_text_from_document(path, document_type)
	parsed = parse_invoice_text(text, source_name=path.name)

	return {
		"filename": path.name,
		"document_type": document_type,
		"extraction_method": extraction_method,
		"raw_text": text,
		"fields": parsed["fields"],
		"summary": parsed["summary"],
		"confidence": parsed["confidence"],
	}
