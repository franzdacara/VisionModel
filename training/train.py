from __future__ import annotations

from pathlib import Path


def build_training_plan(dataset_path: str | Path, labels_path: str | Path | None = None) -> dict[str, str | int | None]:
	dataset = Path(dataset_path)
	if not dataset.exists():
		raise FileNotFoundError(f"Dataset path does not exist: {dataset}")

	plan = {
		"dataset_path": str(dataset.resolve()),
		"labels_path": str(Path(labels_path).resolve()) if labels_path else None,
		"status": "ready_for_finetune",
	}

	return plan
