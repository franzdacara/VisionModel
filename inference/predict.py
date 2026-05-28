from __future__ import annotations

import json
import sys

from .extract_fields import extract_invoice_json


def main() -> int:
	if len(sys.argv) < 2:
		print("Usage: python -m inference.predict <invoice_file>")
		return 1

	result = extract_invoice_json(sys.argv[1])
	print(json.dumps(result, indent=2, default=str))
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
