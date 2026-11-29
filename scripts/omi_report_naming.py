"""Deterministic OMI release artifact naming.

A daily sequence is consumed only by an independently QA-certified 100% release.
Build attempts, blocked previews, and failed workflows do not count.
"""
from __future__ import annotations

import re
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Iterable, Mapping

SAST = ZoneInfo("Africa/Johannesburg")
_LABEL = re.compile(r"^OMI Report (\d{2} [A-Za-z]{3} \d{4}) N(\d+)$")


def next_omi_report_label(
    *,
    generated_at: datetime,
    existing_artifact_names: Iterable[str],
    build_status: Mapping[str, object],
    final_gate: Mapping[str, object],
    independent_qa: Mapping[str, object],
) -> str:
    """Return e.g. 'OMI Report 28 Nov 2026 N4', but only after full release QA."""
    if generated_at.tzinfo is None or generated_at.utcoffset() is None:
        raise ValueError("generated_at must be timezone-aware")
    local = generated_at.astimezone(SAST)
    report_date = local.strftime("%d %b %Y")

    if build_status.get("status") != "PASS":
        raise ValueError("OMI build is not PASS")
    workbook_sha = str(build_status.get("workbook_sha256") or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", workbook_sha):
        raise ValueError("OMI build workbook SHA-256 is missing or invalid")

    if final_gate.get("status") != "PASS" or int(final_gate.get("completion_percent") or 0) != 100:
        raise ValueError("Independent final gate has not passed at 100%")
    if final_gate.get("production_ready") is not True:
        raise ValueError("Final gate does not certify production readiness")

    if independent_qa.get("status") != "PASS" or int(independent_qa.get("completion_percent") or 0) != 100:
        raise ValueError("Independent workbook QA has not passed at 100%")
    if str(independent_qa.get("workbook_sha256") or "").strip().lower() != workbook_sha:
        raise ValueError("Independent QA workbook SHA-256 does not match the candidate binary")

    report_period = str(build_status.get("report_period_id") or "").strip()
    if not report_period:
        raise ValueError("Build status lacks the locked report period")
    spine_sha = str(build_status.get("spine_sha256") or "").strip().lower()
    fixture_sha = str(build_status.get("fixture_id_set_sha256") or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", spine_sha) or not re.fullmatch(r"[0-9a-f]{64}", fixture_sha):
        raise ValueError("OMI build status lacks valid source-generation hashes")

    for evidence_name, evidence in (("final gate", final_gate), ("independent QA", independent_qa)):
        if str(evidence.get("report_period_id") or "").strip() != report_period:
            raise ValueError(f"{evidence_name} report period does not match the workbook")
        if str(evidence.get("rolling_spine_sha256") or "").strip().lower() != spine_sha:
            raise ValueError(f"{evidence_name} rolling-spine hash does not match the workbook")
        if str(evidence.get("fixture_id_set_sha256") or "").strip().lower() != fixture_sha:
            raise ValueError(f"{evidence_name} Fixture-ID-set hash does not match the workbook")

    used = []
    prefix = f"OMI Report {report_date} N"
    for artifact_name in existing_artifact_names:
        name = str(artifact_name or "").removesuffix(".xlsx")
        match = _LABEL.fullmatch(name)
        if match and match.group(1) == report_date:
            used.append(int(match.group(2)))
    next_number = max(used, default=0) + 1
    return f"{prefix}{next_number}"
