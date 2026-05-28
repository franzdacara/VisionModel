from pathlib import Path

from fastapi import APIRouter, HTTPException

from ..models.schemas import TrainingRequest, TrainingResponse
from ..services.training_service import inspect_training_inputs


router = APIRouter(prefix="/api/v1/training", tags=["training"])


@router.post("/prepare", response_model=TrainingResponse)
async def prepare_training(config: TrainingRequest) -> TrainingResponse:
    try:
        inspection = inspect_training_inputs(config)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return TrainingResponse(
        status="ready",
        message="Training scaffold validated. Wire this payload into your fine-tuning job when the model and labels are ready.",
        dataset_path=str(Path(config.dataset_path).resolve()),
        labels_path=str(Path(config.labels_path).resolve()) if config.labels_path else None,
        model_name=config.model_name,
        epochs=config.epochs,
        learning_rate=config.learning_rate,
        discovered_files=inspection["discovered_files"],
        label_files=inspection["label_files"],
    )