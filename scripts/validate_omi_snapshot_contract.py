"""Fail-closed alignment checks for the explicitly locked OMI reporting cohort."""
from __future__ import annotations

import csv
import hashlib
import io
from datetime import date
from typing import Any, Mapping


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _fixture_id_digest(ids: list[str]) -> str:
    return _sha256("\n".join(sorted(ids)).encode("utf-8"))


def validate_snapshot_alignment(
    spine_csv: bytes,
    manifest: Mapping[str, Any],
    reconciliation: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> dict[str, Any]:
    """Require reconciliation and FootyStats MI to be derived from one exact spine."""
    if manifest.get("report_period_status") != "LOCKED":
        raise ValueError("FAIL-CLOSED: reporting period is not LOCKED")

    period_id = str(manifest.get("report_period_id") or "").strip()
    start = str(manifest.get("window_start") or "").strip()
    end = str(manifest.get("window_end") or "").strip()
    generated = str(manifest.get("generated_utc") or "").strip()
    if not all((period_id, start, end, generated)):
        raise ValueError("FAIL-CLOSED: locked period manifest is incomplete")
    if date.fromisoformat(end) < date.fromisoformat(start):
        raise ValueError("FAIL-CLOSED: locked report window end precedes start")

    rows = list(csv.DictReader(io.StringIO(spine_csv.decode("utf-8-sig"), newline="")))
    ids = [str(row.get("fixture_id") or "").strip() for row in rows]
    if not rows:
        raise ValueError("FAIL-CLOSED: rolling fixture spine is empty")
    if any(not fixture_id for fixture_id in ids):
        raise ValueError("FAIL-CLOSED: rolling fixture spine contains a blank Fixture ID")
    if len(ids) != len(set(ids)):
        raise ValueError("FAIL-CLOSED: rolling fixture spine contains duplicate Fixture IDs")

    actual_spine_sha = _sha256(spine_csv)
    actual_id_sha = _fixture_id_digest(ids)
    expected_rows = int(manifest.get("fixture_rows") or 0)
    expected_ids = int(manifest.get("unique_provider_fixture_ids") or 0)
    if len(rows) != expected_rows or len(set(ids)) != expected_ids:
        raise ValueError(
            f"FAIL-CLOSED: manifest/spine count mismatch rows={len(rows)}/{expected_rows} "
            f"IDs={len(set(ids))}/{expected_ids}"
        )

    for row in rows:
        fixture_date = str(row.get("date") or "")[:10]
        if not fixture_date:
            raise ValueError("FAIL-CLOSED: fixture date missing from current spine")
        if fixture_date < start or fixture_date > end:
            raise ValueError(
                f"FAIL-CLOSED: fixture {row.get('fixture_id')} date {fixture_date} "
                f"outside locked period {start}..{end}"
            )

    for label, summary in (
        ("reconciliation", reconciliation),
        ("FootyStats intelligence", intelligence),
    ):
        if str(summary.get("source_generated_utc") or "") != generated:
            raise ValueError(
                f"FAIL-CLOSED: {label} source generation does not match current manifest"
            )
        if str(summary.get("rolling_spine_sha256") or "") != actual_spine_sha:
            raise ValueError(
                f"FAIL-CLOSED: {label} rolling-spine SHA does not match current manifest"
            )
        if str(summary.get("fixture_id_set_sha256") or "") != actual_id_sha:
            raise ValueError(
                f"FAIL-CLOSED: {label} Fixture-ID set SHA does not match current manifest"
            )
        if str(summary.get("report_period_id") or "") != period_id:
            raise ValueError(
                f"FAIL-CLOSED: {label} report period does not match locked control"
            )
        if str(summary.get("window_start") or "") != start or str(summary.get("window_end") or "") != end:
            raise ValueError(
                f"FAIL-CLOSED: {label} locked period date bounds do not match control"
            )
        if int(summary.get("governed_fixture_rows") or -1) != len(rows):
            raise ValueError(
                f"FAIL-CLOSED: {label} fixture row count does not match current spine"
            )
        if int(summary.get("unique_provider_fixture_ids") or -1) != len(set(ids)):
            raise ValueError(
                f"FAIL-CLOSED: {label} unique Fixture-ID count does not match current spine"
            )

    return {
        "report_period_id": period_id,
        "window_start": start,
        "window_end": end,
        "source_generated_utc": generated,
        "governed_fixture_rows": len(rows),
        "unique_provider_fixture_ids": len(set(ids)),
        "rolling_spine_sha256": actual_spine_sha,
        "fixture_id_set_sha256": actual_id_sha,
    }
