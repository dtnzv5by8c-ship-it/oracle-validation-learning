"""Fail-closed validation that a fixture generation matches the locked provider selection.

The 50-league governance ceiling and the number of leagues actively selected in the
FootyStats account are deliberately separate. For the December 2026 cycle the
locked config authorizes the 48 currently selected leagues; the two unused Hobby
selection slots are not represented as covered.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Mapping


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTROL = ROOT / "config/master_omi_reporting_period.json"


def validate_active_scope(
    manifest: Mapping[str, Any],
    control: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Raise ValueError unless manifest identity and active provider scope match the lock."""
    if control is None:
        if not DEFAULT_CONTROL.is_file():
            raise ValueError("ACTIVE_SCOPE_CONTROL_MISSING")
        control = json.loads(DEFAULT_CONTROL.read_text(encoding="utf-8"))

    if not isinstance(manifest, Mapping) or not isinstance(control, Mapping):
        raise ValueError("ACTIVE_SCOPE_INPUT_NOT_OBJECT")

    expected = {
        "status": "LOCKED",
        "provider": "FootyStats",
        "timezone": "UTC",
        "governed_leagues": 50,
        "provider_selected_leagues": 48,
        "provider_selection_mode": "chosen_leagues_only",
        "deferred_provider_league_slots": 2,
    }
    for key, value in expected.items():
        if control.get(key) != value:
            raise ValueError(f"ACTIVE_SCOPE_CONTROL_MISMATCH:{key}")

    period_id = str(control.get("period_id") or "").strip()
    if not period_id or manifest.get("report_period_id") != period_id:
        raise ValueError("ACTIVE_SCOPE_REPORT_PERIOD_MISMATCH")

    for key in (
        "governed_leagues",
        "provider_selected_leagues",
        "provider_selection_mode",
        "deferred_provider_league_slots",
    ):
        if manifest.get(key) != control.get(key):
            raise ValueError(f"ACTIVE_SCOPE_MANIFEST_MISMATCH:{key}")

    if manifest.get("provider") != "FootyStats":
        raise ValueError("ACTIVE_SCOPE_PROVIDER_MISMATCH")

    names = manifest.get("selected_league_names")
    if not isinstance(names, list) or len(names) != 48:
        raise ValueError("ACTIVE_SCOPE_SELECTED_LEAGUE_NAMES_COUNT_MISMATCH")
    normalized = [str(name or "").strip().casefold() for name in names]
    if any(not name for name in normalized) or len(set(normalized)) != 48:
        raise ValueError("ACTIVE_SCOPE_SELECTED_LEAGUE_NAMES_INVALID")

    catalogue_hash = str(manifest.get("selected_league_catalogue_sha256") or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", catalogue_hash):
        raise ValueError("ACTIVE_SCOPE_CATALOGUE_HASH_INVALID")

    return {
        "status": "PASS",
        "report_period_id": period_id,
        "governed_leagues": 50,
        "provider_selected_leagues": 48,
        "deferred_provider_league_slots": 2,
        "provider_selection_mode": "chosen_leagues_only",
        "selected_league_catalogue_sha256": catalogue_hash,
    }


def validate_active_scope_files(
    manifest_path: str | Path = ROOT / "data/fixtures/governed_50league_current_manifest.json",
    control_path: str | Path = DEFAULT_CONTROL,
) -> dict[str, Any]:
    manifest_file = Path(manifest_path)
    control_file = Path(control_path)
    if not manifest_file.is_file() or not control_file.is_file():
        raise ValueError("ACTIVE_SCOPE_REQUIRED_FILE_MISSING")
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    control = json.loads(control_file.read_text(encoding="utf-8"))
    return validate_active_scope(manifest, control)


if __name__ == "__main__":
    result = validate_active_scope_files()
    print(json.dumps(result, sort_keys=True))
