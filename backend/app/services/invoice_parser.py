from __future__ import annotations

import re
from typing import Any

from ..models.schemas import ExtractedField


AMOUNT_PATTERN = re.compile(r"(?<!\w)(?:[$€£]?\s?\d{1,3}(?:[,.]\d{3})*(?:[,.]\d{2}))")
DATE_PATTERN = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|\d{2}-\d{2}-\d{4}|\w{3,9}\s+\d{1,2},\s+\d{4})\b",
    re.IGNORECASE,
)


def parse_invoice_text(text: str, source_name: str | None = None) -> dict[str, Any]:
    normalized_text = text.replace("\r\n", "\n")
    lines = [line.strip() for line in normalized_text.split("\n") if line.strip()]

    invoice_number = _match_label_value(normalized_text, [r"invoice\s*(?:number|no\.?|#)\s*[:\-]?\s*([A-Z0-9\-_/]+)"])
    invoice_date = _match_label_value(normalized_text, [r"invoice\s*date\s*[:\-]?\s*([A-Za-z0-9,\-/ ]+)"])
    due_date = _match_label_value(normalized_text, [r"due\s*date\s*[:\-]?\s*([A-Za-z0-9,\-/ ]+)"])
    subtotal = _match_money_value(normalized_text, [r"subtotal\s*[:\-]?\s*([\$€£]?\s?\d[\d,\. ]*)"])
    tax = _match_money_value(normalized_text, [r"(?:tax|vat)\s*[:\-]?\s*([\$€£]?\s?\d[\d,\. ]*)"])
    total = _match_money_value(
        normalized_text,
        [
            r"(?:grand\s*total|amount\s*due|balance\s*due|total\s*due)\s*[:\-]?\s*([\$€£]?\s?\d[\d,\. ]*)",
            r"^total\s*[:\-]?\s*([\$€£]?\s?\d[\d,\. ]*)$",
        ],
    )

    currency = _detect_currency(normalized_text)
    vendor_name = _infer_vendor_name(lines)

    fields = {
        "invoice_number": _build_field(invoice_number, source="label_regex"),
        "invoice_date": _build_field(invoice_date, source="label_regex"),
        "due_date": _build_field(due_date, source="label_regex"),
        "vendor_name": _build_field(vendor_name, source="layout_heuristic"),
        "subtotal": _build_field(subtotal, source="label_regex"),
        "tax": _build_field(tax, source="label_regex"),
        "total": _build_field(total, source="label_regex"),
        "currency": _build_field(currency, source="symbol_heuristic"),
    }

    confidence = round(sum(field.confidence for field in fields.values()) / max(len(fields), 1), 2)

    return {
        "fields": fields,
        "summary": {
            "source_name": source_name,
            "line_count": len(lines),
            "has_dates": bool(DATE_PATTERN.search(normalized_text)),
            "has_amounts": bool(AMOUNT_PATTERN.search(normalized_text)),
        },
        "confidence": confidence,
    }


def _build_field(value: str | None, source: str) -> ExtractedField:
    if not value:
        return ExtractedField(value=None, confidence=0.0, source=source)

    return ExtractedField(value=value.strip(), confidence=0.9, source=source)


def _match_label_value(text: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if match:
            return _clean_value(match.group(1))

    return None


def _match_money_value(text: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if match:
            return _clean_value(match.group(1))

    money_match = AMOUNT_PATTERN.search(text)
    return _clean_value(money_match.group(0)) if money_match else None


def _detect_currency(text: str) -> str | None:
    if "$" in text:
        return "USD"
    if "€" in text:
        return "EUR"
    if "£" in text:
        return "GBP"

    return None


def _infer_vendor_name(lines: list[str]) -> str | None:
    for line in lines[:8]:
        cleaned = re.sub(r"[^A-Za-z0-9 &.,'/-]", "", line).strip()
        if cleaned and len(cleaned) > 2 and not re.search(r"invoice|receipt|bill", cleaned, flags=re.IGNORECASE):
            return cleaned

    return lines[0] if lines else None


def _clean_value(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip(" :-\t")