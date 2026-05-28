from __future__ import annotations

from pathlib import Path


def collect_dataset_manifest(dataset_path: str | Path) -> dict[str, int | str]:
	path = Path(dataset_path)
	if not path.exists():
		raise FileNotFoundError(f"Dataset path does not exist: {path}")

	if not path.is_dir():
		raise ValueError(f"Dataset path must be a directory: {path}")

	return {
		"dataset_path": str(path.resolve()),
		"file_count": sum(1 for item in path.rglob("*") if item.is_file()),
	}
