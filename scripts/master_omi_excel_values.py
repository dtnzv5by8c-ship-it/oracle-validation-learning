"""Safe conversion of structured evidence values to Excel-compatible cells."""
from __future__ import annotations

import json
from typing import Any


def excel_cell_value(value: Any) -> Any:
    """Preserve scalar Excel values and encode structured values as deterministic JSON."""
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return value


def excel_integer_value(value: Any, field_name: str = "numeric field") -> int:
    """Convert a numeric Excel input to a true integer cell value or fail closed."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a whole number, not a boolean")
    try:
        numeric = float(str(value).strip().replace(",", ""))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must contain a numeric value") from exc
    if not numeric.is_integer():
        raise ValueError(f"{field_name} must be a whole number")
    return int(numeric)
