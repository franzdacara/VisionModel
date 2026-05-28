# VisionModel Invoice AI

FastAPI backend for invoice OCR and JSON extraction, with a training scaffold you can later wire to a real fine-tuning pipeline.

## Run

Install dependencies and start the API from the `backend` folder:

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

## Endpoints

- `GET /health` - health check
- `POST /api/v1/invoices/extract` - upload a PDF or image and get structured invoice JSON
- `POST /api/v1/training/prepare` - validate dataset paths for future fine-tuning

## Notes

- PDF text extraction uses PyMuPDF.
- OCR fallback uses Pillow and pytesseract.
- The training endpoint is a scaffold; it validates inputs but does not train a model yet.