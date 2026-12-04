"""Safe conversion of structured evidence values to Excel-compatible cells."""
from __future__ import annotations

import json
from typing import Any


def excel_cell_value(value: Any) -> Any:
    """Preserve scalar Excel values and encode structured values as deterministic JSON."""
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return value
