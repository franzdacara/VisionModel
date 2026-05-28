from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, HTTPException, UploadFile

from ..models.schemas import InvoiceExtractionResponse
from ..services.document_service import detect_document_type, extract_text_from_document
from ..services.invoice_parser import parse_invoice_text


router = APIRouter(prefix="/api/v1/invoices", tags=["invoices"])


@router.post("/extract", response_model=InvoiceExtractionResponse)
async def extract_invoice(file: UploadFile = File(...)) -> InvoiceExtractionResponse:
    file_name = file.filename or "document"
    suffix = Path(file_name).suffix or ".bin"
    document_type = detect_document_type(file_name, file.content_type)

    try:
        with NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(await file.read())
            temp_path = Path(temp_file.name)

        text, extraction_method = extract_text_from_document(temp_path, document_type)
        parsed = parse_invoice_text(text, source_name=file_name)

        return InvoiceExtractionResponse(
            filename=file_name,
            document_type=document_type,
            extraction_method=extraction_method,
            raw_text=text,
            fields=parsed["fields"],
            summary=parsed["summary"],
            confidence=parsed["confidence"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        if "temp_path" in locals() and temp_path.exists():
            temp_path.unlink(missing_ok=True)