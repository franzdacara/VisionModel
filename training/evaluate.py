from __future__ import annotations

from typing import Any


def compare_prediction_to_label(prediction: dict[str, Any], label: dict[str, Any]) -> dict[str, float]:
	comparable_keys = ["invoice_number", "invoice_date", "due_date", "subtotal", "tax", "total", "currency"]
	matched = 0

	for key in comparable_keys:
		prediction_value = prediction.get("fields", {}).get(key, {}).get("value")
		label_value = label.get(key)
		if prediction_value and label_value and str(prediction_value).strip() == str(label_value).strip():
			matched += 1

	score = matched / len(comparable_keys)
	return {"exact_match_score": round(score, 3)}
