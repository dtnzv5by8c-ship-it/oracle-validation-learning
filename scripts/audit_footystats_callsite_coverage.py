"""Offline repository-wide audit of executable FootyStats API call sites.

This audit makes no network requests. It scans runtime scripts and GitHub
workflow definitions for provider host and secret references, then verifies
every direct provider caller is routed through the shared durable budget client.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
PROVIDER_HOSTS = ("api.football-data-api.com", "www.football-data-api.com")
DIRECT_CALLERS = (
    ".github/workflows/footystats-selected50-catalogue-resolver.yml",
    ".github/workflows/oracle-50league-upcoming-mi-build.yml",
    ".github/workflows/oracle-public-fixture-actuals-integrity.yml",
    ".github/workflows/oracle-public-fixture-reconciliation.yml",
    ".github/workflows/oracle-public-footystats-market-intelligence.yml",
    ".github/workflows/oracle-public-schedule-difference-diagnostic.yml",
    ".github/workflows/oracle-public-selected50-current-gap-probe.yml",
    "scripts/footystats_match_potential_enrichment.py",
    "scripts/oracle_footystats_form_rebuild.py",
    "scripts/oracle_selected50_one_season_identity_probe.py",
)
SHARED_CLIENT = "scripts/footystats_shared_budget.py"
SCRIPT_WRAPPERS = {
    ".github/workflows/oracle-footystats-form-rebuild.yml":
        "scripts/oracle_footystats_form_rebuild.py",
    ".github/workflows/oracle-public-current-footystats-fixture-intelligence.yml":
        "scripts/footystats_match_potential_enrichment.py",
}
SECRET_REFERENCE_FILES = (
    *DIRECT_CALLERS,
    *SCRIPT_WRAPPERS.keys(),
    ".github/workflows/oracle-secrets-presence-check.yml",
)
NON_CALLING_SECRET_CHECK = ".github/workflows/oracle-secrets-presence-check.yml"
QUEUE_MARKERS = (
    "oracle-footystats-global-budget",
    "cancel-in-progress: false",
    "queue: max",
    "budget_reservation_id:",
    "coordinator_run_id:",
)


def _runtime_sources(root: Path) -> Iterable[Path]:
    """Enumerate executable scripts and workflow definitions, not docs/data/tests."""
    for folder in (root / "scripts", root / ".github" / "workflows"):
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.suffix.lower() in {
                ".py", ".yml", ".yaml", ".sh", ".ps1"
            }:
                yield path


def audit_repository(root: Path = ROOT) -> dict:
    errors: list[str] = []
    discovered_host_refs: set[str] = set()
    discovered_secret_refs: set[str] = set()

    for path in _runtime_sources(root):
        relative = path.relative_to(root).as_posix()
        # The auditor necessarily contains provider-host and secret-name patterns;
        # it is policy code, not a provider caller or credential consumer.
        if relative == "scripts/audit_footystats_callsite_coverage.py":
            continue
        try:
            source = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"RUNTIME_SOURCE_NOT_UTF8:{relative}")
            continue
        if any(host in source for host in PROVIDER_HOSTS):
            discovered_host_refs.add(relative)
        if "FOOTYSTATS_API_KEY" in source:
            discovered_secret_refs.add(relative)

    expected_host_refs = set(DIRECT_CALLERS) | {SHARED_CLIENT}
    for relative in sorted(discovered_host_refs - expected_host_refs):
        errors.append(f"UNCLASSIFIED_PROVIDER_HOST_REFERENCE:{relative}")
    for relative in sorted(expected_host_refs - discovered_host_refs):
        errors.append(f"EXPECTED_PROVIDER_HOST_REFERENCE_MISSING:{relative}")

    for relative in DIRECT_CALLERS:
        path = root / relative
        if not path.is_file():
            errors.append(f"DIRECT_CALLER_FILE_MISSING:{relative}")
            continue
        source = path.read_text(encoding="utf-8")
        if "BudgetedFootyStatsClient" not in source:
            errors.append(f"SHARED_CLIENT_NOT_USED:{relative}")
        if "budget_client.urlopen(" not in source:
            errors.append(f"BUDGETED_HTTP_CALL_MISSING:{relative}")
        if relative.startswith(".github/workflows/"):
            for marker in QUEUE_MARKERS:
                if marker not in source:
                    errors.append(f"PROVIDER_WORKFLOW_GUARD_MISSING:{relative}:{marker}")

    for workflow, script in SCRIPT_WRAPPERS.items():
        path = root / workflow
        if not path.is_file():
            errors.append(f"PROVIDER_SCRIPT_WRAPPER_MISSING:{workflow}")
            continue
        source = path.read_text(encoding="utf-8")
        if script not in source:
            errors.append(f"PROVIDER_SCRIPT_NOT_INVOKED:{workflow}:{script}")
        for marker in QUEUE_MARKERS:
            if marker not in source:
                errors.append(f"PROVIDER_WRAPPER_GUARD_MISSING:{workflow}:{marker}")

    expected_secret_refs = set(SECRET_REFERENCE_FILES)
    for relative in sorted(discovered_secret_refs - expected_secret_refs):
        errors.append(f"UNCLASSIFIED_PROVIDER_SECRET_REFERENCE:{relative}")
    for relative in sorted(expected_secret_refs - discovered_secret_refs):
        errors.append(f"EXPECTED_PROVIDER_SECRET_REFERENCE_MISSING:{relative}")

    secret_check = root / NON_CALLING_SECRET_CHECK
    if secret_check.is_file():
        source = secret_check.read_text(encoding="utf-8")
        if any(host in source for host in PROVIDER_HOSTS) or "budget_client.urlopen(" in source:
            errors.append("SECRET_PRESENCE_CHECK_MUST_NOT_CALL_PROVIDER")

    report = {
        "status": "PASS" if not errors else "FAIL",
        "discovered_provider_host_references": sorted(discovered_host_refs),
        "expected_budgeted_direct_callers": list(DIRECT_CALLERS),
        "shared_budget_client": SHARED_CLIENT,
        "provider_script_wrappers": SCRIPT_WRAPPERS,
        "discovered_provider_secret_references": sorted(discovered_secret_refs),
        "network_requests_made": 0,
        "errors": errors,
    }
    if errors:
        raise RuntimeError(json.dumps(report, indent=2, sort_keys=True))
    return report


if __name__ == "__main__":
    print(json.dumps(audit_repository(), indent=2, sort_keys=True))
