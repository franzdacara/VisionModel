from __future__ import annotations

from pathlib import Path
from typing import Any

from ..models.schemas import TrainingRequest


def inspect_training_inputs(config: TrainingRequest) -> dict[str, Any]:
    dataset_path = Path(config.dataset_path)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset path does not exist: {dataset_path}")

    if not dataset_path.is_dir():
        raise ValueError(f"Dataset path must be a directory: {dataset_path}")

    discovered_files = sum(1 for path in dataset_path.rglob("*") if path.is_file())

    label_files = 0
    if config.labels_path:
        labels_path = Path(config.labels_path)
        if not labels_path.exists():
            raise FileNotFoundError(f"Labels path does not exist: {labels_path}")
        if not labels_path.is_dir():
            raise ValueError(f"Labels path must be a directory: {labels_path}")

        label_files = sum(1 for path in labels_path.rglob("*") if path.is_file())

    return {
        "discovered_files": discovered_files,
        "label_files": label_files,
    }