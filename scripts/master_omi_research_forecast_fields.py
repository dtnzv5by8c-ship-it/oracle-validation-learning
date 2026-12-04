"""Fail-closed, scoreline-consistent JI:JN research forecast admission.

This module never creates forecasts. It reads an immutable per-fixture sidecar
only when the sidecar's source hashes, period, trust/admission status and
pre-kickoff chronology match the active 50-league generation. The six outputs
are then recomputed from one joint scoreline probability matrix.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[1]
SIDECAR = ROOT / "research/six_field_forecasting/current_six_field_forecasts.csv"
META = ROOT / "research/six_field_forecasting/current_six_field_forecasts_meta.json"

HEADINGS = (
    "Research Predicted Total Goals",
    "Research Total Goals Probability %",
    "Research Predicted Match Outcome",
    "Research Match Outcome Probability %",
    "Research Scoring Profile",
    "Research Scoring Profile Probability %",
)
NUMERIC_HEADINGS = {
    HEADINGS[0], HEADINGS[1], HEADINGS[3], HEADINGS[5],
}
OUTCOME_LABELS = ("HOME_WIN", "DRAW", "AWAY_WIN")
PROFILES = ("LOW", "HIGH")
DEFAULT_REASON = "UNAVAILABLE: RESEARCH_SIDECAR_NOT_ADMITTED"


def _unavailable(reason: str) -> dict[str, str]:
    return {heading: reason for heading in HEADINGS}


def _parse_utc(value: Any):
    from datetime import datetime, timezone
    raw = str(value or "").strip()
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _hash_ids(ids: list[str]) -> str:
    return hashlib.sha256("\n".join(sorted(ids)).encode("utf-8")).hexdigest()


@lru_cache(maxsize=1)
def _load_sidecar() -> tuple[dict[str, dict[str, str]], dict[str, Any], str | None]:
    if not SIDECAR.is_file() or not META.is_file():
        return {}, {}, "UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_MISSING"
    try:
        meta = json.loads(META.read_text(encoding="utf-8"))
        raw = SIDECAR.read_bytes()
        with SIDECAR.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
    except Exception:
        return {}, {}, "UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_INVALID"

    expected_file_hash = str(meta.get("sidecar_sha256") or "").strip()
    actual_file_hash = hashlib.sha256(raw).hexdigest()
    if not expected_file_hash or expected_file_hash != actual_file_hash:
        return {}, meta, "UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_HASH_MISMATCH"

    by_id: dict[str, dict[str, str]] = {}
    for row in rows:
        fixture_id = str(row.get("fixture_id") or "").strip()
        if not fixture_id or fixture_id in by_id:
            return {}, meta, "UNAVAILABLE: CURRENT_RESEARCH_FIXTURE_ID_INVALID"
        by_id[fixture_id] = row

    actual_set_hash = _hash_ids(list(by_id))
    if actual_set_hash != str(meta.get("fixture_id_set_sha256") or ""):
        return {}, meta, "UNAVAILABLE: CURRENT_RESEARCH_FIXTURE_SET_HASH_MISMATCH"
    return by_id, meta, None


def _derive_from_scoreline_matrix(raw_matrix: Any) -> dict[str, Any] | None:
    try:
        matrix = json.loads(raw_matrix) if isinstance(raw_matrix, str) else raw_matrix
        if not isinstance(matrix, list) or len(matrix) < 3:
            return None
        width = len(matrix)
        if any(not isinstance(row, list) or len(row) != width for row in matrix):
            return None
        vals = []
        for row in matrix:
            parsed = [float(x) for x in row]
            if any(not math.isfinite(x) or x < 0 for x in parsed):
                return None
            vals.append(parsed)
        mass = sum(sum(row) for row in vals)
        if abs(mass - 1.0) > 1e-6:
            return None
    except (TypeError, ValueError, json.JSONDecodeError):
        return None

    total_dist = [0.0] * (2 * width - 1)
    p_home = p_draw = p_away = 0.0
    for h, row in enumerate(vals):
        for a, probability in enumerate(row):
            total_dist[h + a] += probability
            if h > a:
                p_home += probability
            elif h == a:
                p_draw += probability
            else:
                p_away += probability

    modal_total = max(range(len(total_dist)), key=lambda n: total_dist[n])
    p_low = sum(total_dist[:3])
    p_high = max(0.0, 1.0 - p_low)
    outcome_probs = (p_home, p_draw, p_away)
    outcome_index = max(range(3), key=lambda n: outcome_probs[n])
    profile_index = 0 if p_low >= p_high else 1
    return {
        HEADINGS[0]: int(modal_total),
        HEADINGS[1]: round(total_dist[modal_total] * 100.0, 6),
        HEADINGS[2]: OUTCOME_LABELS[outcome_index],
        HEADINGS[3]: round(outcome_probs[outcome_index] * 100.0, 6),
        HEADINGS[4]: PROFILES[profile_index],
        HEADINGS[5]: round(max(p_low, p_high) * 100.0, 6),
        "probability_mass": mass,
    }


def research_six_field_fields(
    fixture: Mapping[str, Any],
    manifest: Mapping[str, Any],
    spine_sha256: str,
    fixture_id_set_sha256: str,
) -> dict[str, Any]:
    """Return JI:JN, or six explicit unavailable classifications."""
    by_id, meta, load_error = _load_sidecar()
    if load_error:
        return _unavailable(load_error)

    # Explicit research-only admission and independent result-source policy are
    # separate conditions. A completed backtest by itself is not admission.
    if meta.get("admission_status") != "RESEARCH_ELIGIBLE":
        return _unavailable("UNAVAILABLE: RESEARCH_MODEL_NOT_ADMITTED")
    if meta.get("source_trust_policy_status") != "APPROVED":
        return _unavailable("UNAVAILABLE: RESULT_SOURCE_TRUST_POLICY_NOT_APPROVED")
    if not str(meta.get("release_status") or "").startswith("RESEARCH_ONLY"):
        return _unavailable("UNAVAILABLE: RESEARCH_RELEASE_STATUS_INVALID")
    if meta.get("oracle_v1_6_use") is not False or meta.get("betting_eligible") is not False:
        return _unavailable("UNAVAILABLE: RESEARCH_PRODUCTION_ISOLATION_INVALID")
    if not str(meta.get("model_version") or "").strip():
        return _unavailable("UNAVAILABLE: RESEARCH_MODEL_VERSION_MISSING")
    training_cutoff = _parse_utc(meta.get("training_cutoff_exclusive"))
    if training_cutoff is None:
        return _unavailable("UNAVAILABLE: RESEARCH_TRAINING_CUTOFF_MISSING")

    if meta.get("report_period_id") != manifest.get("report_period_id"):
        return _unavailable("UNAVAILABLE: RESEARCH_REPORT_PERIOD_MISMATCH")
    if meta.get("rolling_spine_sha256") != spine_sha256:
        return _unavailable("UNAVAILABLE: RESEARCH_ROLLING_SPINE_HASH_MISMATCH")
    if meta.get("fixture_id_set_sha256") != fixture_id_set_sha256:
        return _unavailable("UNAVAILABLE: RESEARCH_FIXTURE_SET_HASH_MISMATCH")
    if len(by_id) != int(manifest.get("fixture_rows") or -1):
        return _unavailable("UNAVAILABLE: RESEARCH_FIXTURE_ROW_COUNT_MISMATCH")

    fixture_id = str(fixture.get("fixture_id") or "").strip()
    row = by_id.get(fixture_id)
    if row is None:
        return _unavailable("UNAVAILABLE: RESEARCH_FIXTURE_NOT_FOUND")
    if row.get("report_period_id") != manifest.get("report_period_id"):
        return _unavailable("UNAVAILABLE: RESEARCH_ROW_PERIOD_MISMATCH")
    if row.get("rolling_spine_sha256") != spine_sha256:
        return _unavailable("UNAVAILABLE: RESEARCH_ROW_SPINE_HASH_MISMATCH")
    if row.get("fixture_id_set_sha256") != fixture_id_set_sha256:
        return _unavailable("UNAVAILABLE: RESEARCH_ROW_FIXTURE_SET_HASH_MISMATCH")
    if row.get("research_status") != "RESEARCH_ELIGIBLE":
        return _unavailable("UNAVAILABLE: RESEARCH_ROW_NOT_ADMITTED")
    if str(row.get("model_version") or "") != str(meta.get("model_version") or ""):
        return _unavailable("UNAVAILABLE: RESEARCH_ROW_MODEL_VERSION_MISMATCH")
    # Recheck the complete row identity, not only the fixture ID. The cohort
    # hash binds the source file; these row checks catch a wrongly keyed sidecar.
    for row_key, fixture_key in (
        ("date","date"),
        ("league_season_id","league_season_id"),
        ("provider_home_id","provider_home_id"),
        ("provider_away_id","provider_away_id"),
        ("home_team","home_team"),
        ("away_team","away_team"),
        ("league_code","league_code"),
    ):
        if str(row.get(row_key) or "").strip() != str(fixture.get(fixture_key) or "").strip():
            return _unavailable(f"UNAVAILABLE: RESEARCH_ROW_IDENTITY_MISMATCH:{row_key}")

    kickoff = _parse_utc(fixture.get("kickoff_utc"))
    row_kickoff = _parse_utc(row.get("kickoff_utc"))
    forecast_as_of = _parse_utc(row.get("forecast_as_of_utc"))
    feature_cutoff = _parse_utc(row.get("feature_cutoff_utc"))
    if kickoff is None or row_kickoff is None or row_kickoff != kickoff:
        return _unavailable("UNAVAILABLE: RESEARCH_FIXTURE_KICKOFF_MISMATCH")
    if forecast_as_of is None or feature_cutoff is None:
        return _unavailable("UNAVAILABLE: RESEARCH_ROW_CHRONOLOGY_MISSING")
    if not (training_cutoff < feature_cutoff <= forecast_as_of < kickoff):
        return _unavailable("UNAVAILABLE: RESEARCH_CHRONOLOGY_ORDER_INVALID")

    derived = _derive_from_scoreline_matrix(row.get("scoreline_probability_matrix_json"))
    if derived is None:
        return _unavailable("UNAVAILABLE: RESEARCH_SCORELINE_DISTRIBUTION_INVALID")
    return {heading: derived[heading] for heading in HEADINGS}
