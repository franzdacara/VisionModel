from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes.health import router as health_router
from .routes.invoices import router as invoices_router
from .routes.training import router as training_router


app = FastAPI(
	title="VisionModel Invoice AI",
	version="0.1.0",
	description="Invoice OCR and JSON extraction API with a training scaffold for future model fine-tuning.",
)

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(invoices_router)
app.include_router(training_router)


@app.get("/")
async def root() -> dict[str, str]:
	return {
		"name": "VisionModel Invoice AI",
		"status": "ok",
		"docs": "/docs",
		"api_base": "/api/v1",
	}
