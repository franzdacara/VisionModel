from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class ExtractedField(BaseModel):
    value: Optional[str] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    source: str = "heuristic"


class InvoiceExtractionResponse(BaseModel):
    filename: str
    document_type: str
    extraction_method: str
    raw_text: str
    fields: dict[str, ExtractedField]
    summary: dict[str, Any] = Field(default_factory=dict)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class TrainingRequest(BaseModel):
    dataset_path: str = Field(..., description="Path to the invoice dataset folder.")
    labels_path: Optional[str] = Field(default=None, description="Optional path to invoice labels.")
    model_name: str = Field(default="microsoft/layoutlmv3-base")
    epochs: int = Field(default=3, ge=1, le=100)
    learning_rate: float = Field(default=5e-5, gt=0.0)


class TrainingResponse(BaseModel):
    status: str
    message: str
    dataset_path: str
    labels_path: Optional[str] = None
    model_name: str
    epochs: int
    learning_rate: float
    discovered_files: int
    label_files: int