#!/usr/bin/env python3
"""Fail the Master OMI export if verified FootyStats match potentials do not pull through.

This is an offline release gate. It never calls the provider and does not modify
the workbook. Each source value is checked against the persistent cache using
exact Fixture ID, both provider team IDs, season, kickoff, team labels, trusted
source-generation lineage, provider match status and strict pre-kickoff capture.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SPINE = ROOT / "data/fixtures/governed_50league_current.csv"
CACHE = ROOT / "recovery/fixtures/current/intelligence/footystats_match_potential_cache.csv"
CACHE_MANIFEST = ROOT / "recovery/fixtures/current/intelligence/footystats_match_potential_cache_manifest.json"
BUILD_STATUS = ROOT / "data/master_omi_current_build_status.json"

FIELD_MAP = {
    "FootyStats BTTS Potential %": ("fs_btts_potential", "btts_potential"),
    "FootyStats Over 1.5 Potential %": ("fs_o15_potential", "o15_potential"),
    "FootyStats Over 2.5 Potential %": ("fs_o25_potential", "o25_potential"),
    "FootyStats Under 4.5 Potential %": ("fs_u45_potential", "u45_potential"),
}
IDENTITY_FIELDS = (
    ("fixture_id", "fs_match_potential_match_id"),
    ("provider_home_id", "fs_match_potential_home_id"),
    ("provider_away_id", "fs_match_potential_away_id"),
    ("league_season_id", "fs_match_potential_season_id"),
    ("kickoff_utc", "fs_match_potential_kickoff_utc"),
)


def norm(value: Any) -> str:
    return str(value if value is not None else "").strip()


def parse_utc(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return None
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def trusted_generations(manifest: dict[str, Any]) -> set[tuple[str, str, str]]:
    return {
        (
            norm(item.get("source_rolling_spine_sha256")),
            norm(item.get("source_fixture_id_set_sha256")),
            norm(item.get("source_report_period_id")),
        )
        for item in manifest.get("source_generations", [])
        if norm(item.get("source_rolling_spine_sha256"))
        and norm(item.get("source_fixture_id_set_sha256"))
        and norm(item.get("source_report_period_id"))
    }


def source_generation(row: dict[str, Any]) -> tuple[str, str, str]:
    return (
        norm(row.get("fs_match_potential_spine_sha256")),
        norm(row.get("fs_match_potential_fixture_id_set_sha256")),
        norm(row.get("fs_match_potential_report_period_id")),
    )


def cache_row_is_admissible(
    cache_row: dict[str, Any],
    fixture: dict[str, Any],
    trusted: set[tuple[str, str, str]],
) -> bool:
    """Apply exact identity and temporal admission rules to one cached response."""
    for fixture_key, cache_key in IDENTITY_FIELDS:
        if norm(fixture.get(fixture_key)) != norm(cache_row.get(cache_key)):
            return False
    if norm(fixture.get("home_team")) != norm(cache_row.get("home_team")):
        return False
    if norm(fixture.get("away_team")) != norm(cache_row.get("away_team")):
        return False
    if source_generation(cache_row) not in trusted:
        return False
    if norm(cache_row.get("fs_match_potential_status")) != "VERIFIED_PRE_KICKOFF":
        return False
    if norm(cache_row.get("fs_match_potential_provider_match_status")).lower() != "incomplete":
        return False
    try:
        if int(float(cache_row.get("fs_match_potential_provider_no_home_away"))) != 0:
            return False
    except (TypeError, ValueError):
        return False
    kickoff = parse_utc(fixture.get("kickoff_utc"))
    retrieved = parse_utc(cache_row.get("fs_match_potential_retrieved_utc"))
    return kickoff is not None and retrieved is not None and retrieved < kickoff


def direct_values(cache_row: dict[str, Any]) -> dict[str, float]:
    """Return only source-key-verified numeric provider fields, including valid zeroes."""
    output: dict[str, float] = {}
    for _, (field, provider_key) in FIELD_MAP.items():
        if norm(cache_row.get(field + "_status")) != "DIRECT_PROVIDER":
            continue
        if norm(cache_row.get(field + "_source_key")) != provider_key:
            continue
        try:
            value = float(cache_row.get(field))
        except (TypeError, ValueError):
            continue
        if 0 <= value <= 100:
            output[field] = value
    return output


def expected_values(
    fixtures: list[dict[str, str]],
    cache_rows: list[dict[str, str]],
    manifest: dict[str, Any],
) -> dict[str, dict[str, float]]:
    trusted = trusted_generations(manifest)
    by_identity: dict[tuple[str, str, str, str, str], list[dict[str, str]]] = {}
    for row in cache_rows:
        key = (
            norm(row.get("fixture_id")),
            norm(row.get("fs_match_potential_home_id")),
            norm(row.get("fs_match_potential_away_id")),
            norm(row.get("fs_match_potential_season_id")),
            norm(row.get("fs_match_potential_kickoff_utc")),
        )
        by_identity.setdefault(key, []).append(row)

    expected: dict[str, dict[str, float]] = {}
    for fixture in fixtures:
        fid = norm(fixture.get("fixture_id"))
        key = (
            fid,
            norm(fixture.get("provider_home_id")),
            norm(fixture.get("provider_away_id")),
            norm(fixture.get("league_season_id")),
            norm(fixture.get("kickoff_utc")),
        )
        candidates = [
            row for row in by_identity.get(key, [])
            if cache_row_is_admissible(row, fixture, trusted)
        ]
        if not candidates:
            expected[fid] = {}
            continue
        candidates.sort(key=lambda row: parse_utc(row.get("fs_match_potential_retrieved_utc")) or datetime.min.replace(tzinfo=timezone.utc))
        expected[fid] = direct_values(candidates[-1])
    return expected


def run_validation(workbook_path: Path) -> dict[str, Any]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise SystemExit("OMI_FOOTYSTATS_POTENTIAL_GATE_REQUIRES_OPENPYXL") from exc
    for path in (SPINE, CACHE, CACHE_MANIFEST, BUILD_STATUS, workbook_path):
        if not path.is_file() or path.stat().st_size == 0:
            raise SystemExit(f"OMI_FOOTYSTATS_POTENTIAL_GATE_INPUT_MISSING:{path}")

    fixtures = read_csv(SPINE)
    cache_rows = read_csv(CACHE)
    manifest = json.loads(CACHE_MANIFEST.read_text(encoding="utf-8"))
    build_status = json.loads(BUILD_STATUS.read_text(encoding="utf-8"))
    audit = manifest.get("audit_against_current_spine") or {}
    if audit.get("current_fixture_rows") != len(fixtures):
        raise SystemExit(
            "OMI_FOOTYSTATS_POTENTIAL_GATE_STALE_CACHE_AUDIT "
            f"manifest_rows={audit.get('current_fixture_rows')} current_spine_rows={len(fixtures)}"
        )
    if manifest.get("status") != "VERIFIED_HISTORICAL_SOURCE_CACHE":
        raise SystemExit("OMI_FOOTYSTATS_POTENTIAL_GATE_UNTRUSTED_CACHE_MANIFEST")

    expected = expected_values(fixtures, cache_rows, manifest)
    expected_counts = {
        field: sum(1 for per_fixture in expected.values() if field in per_fixture)
        for field, _ in FIELD_MAP.values()
    }
    expected_all_four = sum(
        1 for per_fixture in expected.values()
        if all(field in per_fixture for field, _ in FIELD_MAP.values())
    )
    manifest_all_four = audit.get("all_four_numeric_direct_fields")
    if manifest_all_four != expected_all_four:
        raise SystemExit(
            "OMI_FOOTYSTATS_POTENTIAL_GATE_CACHE_MANIFEST_COUNT_MISMATCH "
            f"manifest={manifest_all_four} recomputed={expected_all_four}"
        )

    workbook = load_workbook(workbook_path, read_only=True, data_only=True)
    try:
        if "Market Intelligence CURRENT" not in workbook.sheetnames:
            raise SystemExit("OMI_FOOTYSTATS_POTENTIAL_GATE_CURRENT_SHEET_MISSING")
        ws = workbook["Market Intelligence CURRENT"]
        rows = ws.iter_rows(values_only=True)
        headers = next(rows, None)
        if not headers:
            raise SystemExit("OMI_FOOTYSTATS_POTENTIAL_GATE_CURRENT_SHEET_EMPTY")
        positions = {norm(value): idx for idx, value in enumerate(headers) if norm(value)}
        required = ["Fixture ID", *FIELD_MAP.keys()]
        missing = [name for name in required if name not in positions]
        if missing:
            raise SystemExit("OMI_FOOTYSTATS_POTENTIAL_GATE_HEADERS_MISSING:" + ",".join(missing))

        output_rows: dict[str, tuple[Any, ...]] = {}
        for row in rows:
            fid = norm(row[positions["Fixture ID"]])
            if not fid:
                raise SystemExit("OMI_FOOTYSTATS_POTENTIAL_GATE_EMPTY_FIXTURE_ID")
            if fid in output_rows:
                raise SystemExit("OMI_FOOTYSTATS_POTENTIAL_GATE_DUPLICATE_FIXTURE_ID:" + fid)
            output_rows[fid] = row
    finally:
        workbook.close()

    fixture_ids = {norm(row.get("fixture_id")) for row in fixtures}
    if set(output_rows) != fixture_ids or len(output_rows) != len(fixtures):
        raise SystemExit(
            "OMI_FOOTYSTATS_POTENTIAL_GATE_FIXTURE_PARITY "
            f"spine={len(fixture_ids)} workbook={len(output_rows)}"
        )

    actual_counts = {field: 0 for field, _ in FIELD_MAP.values()}
    mismatches: list[str] = []
    for fid, expected_fields in expected.items():
        row = output_rows[fid]
        for heading, (field, _) in FIELD_MAP.items():
            value = row[positions[heading]]
            expected_value = expected_fields.get(field)
            if expected_value is not None:
                try:
                    actual_value = float(value)
                except (TypeError, ValueError):
                    mismatches.append(f"{fid}:{heading}:EXPECTED_NUMERIC_GOT_{norm(value)[:60]}")
                    continue
                if abs(actual_value - expected_value) > 1e-9:
                    mismatches.append(f"{fid}:{heading}:SOURCE_VALUE_MISMATCH")
                else:
                    actual_counts[field] += 1
            else:
                try:
                    float(value)
                except (TypeError, ValueError):
                    if not norm(value):
                        mismatches.append(f"{fid}:{heading}:BLANK_NOT_EXPLICIT")
                else:
                    mismatches.append(f"{fid}:{heading}:UNVERIFIED_NUMERIC_VALUE")
    if mismatches:
        raise SystemExit(
            "OMI_FOOTYSTATS_POTENTIAL_GATE_ROW_MISMATCHES "
            + json.dumps(mismatches[:25])
        )

    builder_audit = build_status.get("footystats_match_potential_cache_audit") or {}
    builder_counts = builder_audit.get("direct_values_by_field") or {}
    for field, expected_count in expected_counts.items():
        if actual_counts[field] != expected_count:
            raise SystemExit(
                f"OMI_FOOTYSTATS_POTENTIAL_GATE_OUTPUT_COUNT_MISMATCH field={field} "
                f"expected={expected_count} actual={actual_counts[field]}"
            )
        if builder_counts.get(field) != expected_count:
            raise SystemExit(
                f"OMI_FOOTYSTATS_POTENTIAL_GATE_BUILDER_COUNT_MISMATCH field={field} "
                f"expected={expected_count} builder={builder_counts.get(field)}"
            )
    if builder_audit.get("all_four_direct_rows") != expected_all_four:
        raise SystemExit(
            "OMI_FOOTYSTATS_POTENTIAL_GATE_BUILDER_ALL_FOUR_MISMATCH "
            f"expected={expected_all_four} builder={builder_audit.get('all_four_direct_rows')}"
        )

    result = {
        "status": "PASS",
        "fixtures": len(fixtures),
        "eligible_all_four_direct": expected_all_four,
        "explicit_unavailable_or_partial": len(fixtures) - expected_all_four,
        "direct_counts_by_field": actual_counts,
        "provider_api_calls": 0,
        "immutable_a_et_or_v1_6_changed": False,
    }
    print(json.dumps(result, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, default=ROOT / "Master_OMI_Report_CURRENT.xlsx")
    args = parser.parse_args()
    run_validation(args.workbook)


if __name__ == "__main__":
    main()
