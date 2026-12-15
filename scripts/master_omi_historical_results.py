"""Add a separately governed historical-results section to the Master OMI workbook."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from scripts.footystats_historical_results import validate_historical_candidates, parse_utc


HISTORY_DIR = Path("recovery/fixtures/current/historical")
CANDIDATES_CSV = HISTORY_DIR / "period_historical_fixture_candidates.csv"
CANDIDATES_MANIFEST = HISTORY_DIR / "period_historical_fixture_candidates_manifest.json"
RESULTS_CSV = HISTORY_DIR / "period_historical_results.csv"
RESULTS_MANIFEST = HISTORY_DIR / "period_historical_results_manifest.json"

RESULT_FIELDS = [
    "fixture_id", "date", "kickoff_utc", "league_code", "league_season_id",
    "home_team", "away_team", "provider_home_id", "provider_away_id",
    "provider_status", "provider_kickoff_unix", "retrieved_utc",
    "identity_verification", "actuals_status", "home_goals_actual",
    "away_goals_actual", "total_goals_actual", "match_result_actual",
    "btts_actual", "source", "pre_match_features_used",
    "production_prediction_eligible", "reason",
]
FIELD_HELP = {
    "fixture_id": "Exact FootyStats fixture ID. Stored as text; never numerically coerced.",
    "date": "UTC calendar date of the fixture.",
    "kickoff_utc": "Exact fixture kickoff timestamp in UTC; must match the provider detail response.",
    "league_code": "Provider league/competition label from the exact fixture schedule record.",
    "league_season_id": "Exact provider season/competition ID. Stored as text.",
    "home_team": "Home team in provider order.",
    "away_team": "Away team in provider order.",
    "provider_home_id": "Exact provider home-team ID; stored as text.",
    "provider_away_id": "Exact provider away-team ID; stored as text.",
    "provider_status": "Provider match status retrieved after kickoff.",
    "provider_kickoff_unix": "Kickoff epoch returned by exact match details.",
    "retrieved_utc": "Timestamp at which the provider match detail was retrieved.",
    "identity_verification": "Exact Fixture ID, ordered home/away IDs, season ID and kickoff verification result.",
    "actuals_status": "VERIFIED_ACTUALS, NOT_COMPLETED, ACTUALS_MISSING, IDENTITY_MISMATCH or RETRIEVAL_FAILED.",
    "home_goals_actual": "Final home score, numeric only when actuals_status is VERIFIED_ACTUALS.",
    "away_goals_actual": "Final away score, numeric only when actuals_status is VERIFIED_ACTUALS.",
    "total_goals_actual": "Verified sum of final home and away scores.",
    "match_result_actual": "Verified HOME, DRAW or AWAY result.",
    "btts_actual": "Verified YES/NO both-teams-to-score outcome.",
    "source": "Source of the post-kickoff final result.",
    "pre_match_features_used": "Must remain false. This historical-results lane never supplies pre-match model inputs.",
    "production_prediction_eligible": "Must remain false. No post-kickoff retrieval becomes a pre-match prediction.",
    "reason": "Explicit reason for any non-verified status.",
}


def _read_json(path: Path) -> dict:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_ARTIFACT_MISSING:{path.as_posix()}")
    return json.loads(path.read_text(encoding="utf-8"))


def _read_csv(path: Path) -> list[dict]:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_ARTIFACT_MISSING:{path.as_posix()}")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def _ids_hash(values: list[str]) -> str:
    return hashlib.sha256("\n".join(sorted(values)).encode("utf-8")).hexdigest()


def _as_bool(value: object) -> bool:
    return value is True or str(value).strip().lower() == "true"


def _integer(value: object, field: str) -> int:
    if value in (None, "") or isinstance(value, bool):
        raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_SCORE_MISSING:{field}")
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_SCORE_INVALID:{field}") from exc
    if not number.is_integer() or number < 0:
        raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_SCORE_INVALID:{field}")
    return int(number)


def load_and_validate_historical_results(root: Path) -> tuple[list[dict], dict]:
    history_dir = root / HISTORY_DIR
    candidate_csv = history_dir / CANDIDATES_CSV.name
    candidate_manifest_path = history_dir / CANDIDATES_MANIFEST.name
    result_csv = history_dir / RESULTS_CSV.name
    result_manifest_path = history_dir / RESULTS_MANIFEST.name
    period = _read_json(root / "config/master_omi_reporting_period.json")
    candidates = _read_csv(candidate_csv)
    candidate_manifest = _read_json(candidate_manifest_path)
    results = _read_csv(result_csv)
    result_manifest = _read_json(result_manifest_path)

    validate_historical_candidates(candidates, candidate_manifest, period)

    candidate_hash = hashlib.sha256(candidate_csv.read_bytes()).hexdigest()
    if candidate_hash != candidate_manifest.get("candidate_csv_sha256"):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_CSV_HASH")
    candidate_manifest_hash = hashlib.sha256(candidate_manifest_path.read_bytes()).hexdigest()
    result_hash = hashlib.sha256(result_csv.read_bytes()).hexdigest()

    expected_period_id = f"OMI-{period.get('report_start_date')}_{period.get('report_end_date')}"
    if period.get("status") != "LOCKED" or period.get("period_id") != expected_period_id:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_PERIOD_LOCK")
    if period.get("provider") != "FootyStats" or period.get("governed_leagues") != 50:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_PROVIDER_OR_UNIVERSE")
    if candidate_manifest.get("status") != "CANDIDATES_CAPTURED":
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_STATUS")
    if candidate_manifest.get("report_period_id") != expected_period_id:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_PERIOD")
    if candidate_manifest.get("provider") != "FootyStats" or candidate_manifest.get("governed_leagues") != 50:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_PROVIDER_OR_UNIVERSE")
    if candidate_manifest.get("window_start") != period.get("report_start_date") or candidate_manifest.get("window_end") != period.get("report_end_date"):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_WINDOW")
    if candidate_manifest.get("pre_match_features_included") is not False or candidate_manifest.get("results_verified") is not False:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_LANE_CONTAMINATION")
    if candidate_manifest.get("candidate_rows") != len(candidates):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_ROW_COUNT")
    candidate_ids = [str(row.get("fixture_id") or "") for row in candidates]
    if not candidate_ids or any(not value for value in candidate_ids) or len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_ID_SET")
    if _ids_hash(candidate_ids) != candidate_manifest.get("fixture_id_set_sha256"):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_ID_HASH")

    if result_manifest.get("status") != "RESULTS_CAPTURED":
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_STATUS")
    if result_manifest.get("report_period_id") != expected_period_id:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_PERIOD")
    if result_manifest.get("provider") != "FootyStats" or result_manifest.get("governed_leagues") != 50:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_PROVIDER_OR_UNIVERSE")
    if result_manifest.get("window_start") != period.get("report_start_date") or result_manifest.get("window_end") != period.get("report_end_date"):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_WINDOW")
    if result_manifest.get("candidate_manifest_sha256") != candidate_manifest_hash:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_MANIFEST_LINK")
    if result_manifest.get("candidate_csv_sha256") != candidate_hash:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_LINK")
    if result_manifest.get("result_csv_sha256") != result_hash:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_CSV_HASH")
    if result_manifest.get("candidate_fixture_rows") != len(candidates):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_CANDIDATE_ROW_COUNT")
    if result_manifest.get("unique_fixture_ids") != len(set(candidate_ids)):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_UNIQUE_ID_COUNT")
    if result_manifest.get("pre_match_features_included") is not False or result_manifest.get("pre_match_features_used") is not False:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_LANE_CONTAMINATION")
    if result_manifest.get("production_prediction_eligible") is not False:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_PREDICTION_ELIGIBILITY")
    if result_manifest.get("release_ready") is not True:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULTS_NOT_RELEASE_READY")

    result_ids = [str(row.get("fixture_id") or "") for row in results]
    if result_ids != candidate_ids:
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_FIXTURE_ID_PARITY")
    if len(results) != int(result_manifest.get("result_rows", -1)):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_ROW_COUNT")
    if _ids_hash(result_ids) != result_manifest.get("fixture_id_set_sha256"):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_RESULT_ID_HASH")

    counts = Counter()
    for row in results:
        status = str(row.get("actuals_status") or "")
        counts[status] += 1
        try:
            retrieved = parse_utc(row.get("retrieved_utc"), "retrieved_utc")
            kickoff = parse_utc(row.get("kickoff_utc"), "kickoff_utc")
        except ValueError as exc:
            raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_RESULT_TIMESTAMPS:{row.get('fixture_id')}") from exc
        if retrieved <= kickoff:
            raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_RESULT_NOT_POST_KICKOFF:{row.get('fixture_id')}")
        if row.get("source") != "FootyStats Match Details API":
            raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_RESULT_SOURCE:{row.get('fixture_id')}")
        if _as_bool(row.get("pre_match_features_used")):
            raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_PREMATCH_CONTAMINATION:{row.get('fixture_id')}")
        if _as_bool(row.get("production_prediction_eligible")):
            raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_PREDICTION_ELIGIBILITY:{row.get('fixture_id')}")
        if status == "VERIFIED_ACTUALS":
            if row.get("identity_verification") != "EXACT_FIXTURE_HOME_AWAY_SEASON_KICKOFF_MATCH":
                raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_RESULT_IDENTITY:{row.get('fixture_id')}")
            home = _integer(row.get("home_goals_actual"), "home")
            away = _integer(row.get("away_goals_actual"), "away")
            total = _integer(row.get("total_goals_actual"), "total")
            if home + away != total:
                raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_RESULT_TOTAL:{row.get('fixture_id')}")
            expected_result = "HOME" if home > away else "AWAY" if away > home else "DRAW"
            expected_btts = "YES" if home > 0 and away > 0 else "NO"
            if row.get("match_result_actual") != expected_result or row.get("btts_actual") != expected_btts:
                raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_RESULT_DERIVATION:{row.get('fixture_id')}")
            row["_home_numeric"] = home
            row["_away_numeric"] = away
            row["_total_numeric"] = total
        else:
            if any(str(row.get(key) or "").strip() for key in ("home_goals_actual", "away_goals_actual", "total_goals_actual", "match_result_actual", "btts_actual")):
                raise ValueError(f"MASTER_OMI_BLOCKED_NONVERIFIED_HISTORICAL_SCORE_PRESENT:{row.get('fixture_id')}")
            row["_home_numeric"] = row["_away_numeric"] = row["_total_numeric"] = None

    if dict(counts) != result_manifest.get("status_counts"):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_STATUS_COUNTS")
    if result_manifest.get("verified_actuals") != counts.get("VERIFIED_ACTUALS", 0):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_VERIFIED_RESULT_COUNT")
    if result_manifest.get("not_completed") != counts.get("NOT_COMPLETED", 0):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_NOT_COMPLETED_COUNT")
    if counts.get("IDENTITY_MISMATCH", 0) or counts.get("RETRIEVAL_FAILED", 0) or counts.get("ACTUALS_MISSING", 0):
        raise ValueError("MASTER_OMI_BLOCKED_HISTORICAL_UNRESOLVED_RESULTS")
    qa = {
        "status": "PASS",
        "report_period_id": expected_period_id,
        "window_start": period["report_start_date"],
        "window_end": period["report_end_date"],
        "candidate_rows": len(candidates),
        "result_rows": len(results),
        "unique_fixture_ids": len(set(result_ids)),
        "fixture_id_set_sha256": _ids_hash(result_ids),
        "verified_actuals": counts.get("VERIFIED_ACTUALS", 0),
        "not_completed": counts.get("NOT_COMPLETED", 0),
        "status_counts": dict(sorted(counts.items())),
        "candidate_manifest_sha256": candidate_manifest_hash,
        "candidate_csv_sha256": candidate_hash,
        "result_manifest_sha256": hashlib.sha256(result_manifest_path.read_bytes()).hexdigest(),
        "result_csv_sha256": result_hash,
        "pre_match_features_used": False,
        "production_prediction_eligible": False,
        "provider_attempts": result_manifest.get("provider_attempts"),
        "source": "FootyStats Match Details API",
    }
    return results, qa


def write_historical_results_sheets(workbook, root: Path) -> dict:
    """Append exact-ID historical results and QA tabs; no existing sheets are mutated."""
    results, qa = load_and_validate_historical_results(root)
    for name in ("Historical Results", "Historical Results QA"):
        if name in workbook.sheetnames:
            raise ValueError(f"MASTER_OMI_BLOCKED_HISTORICAL_SHEET_NAME_COLLISION:{name}")

    ws = workbook.create_sheet("Historical Results")
    ws.append(RESULT_FIELDS)
    for index, field in enumerate(RESULT_FIELDS, start=1):
        ws.cell(1, index).comment = Comment(FIELD_HELP.get(field, field), "Project Oracle")
        ws.cell(1, index).font = Font(bold=True, color="FFFFFF")
        ws.cell(1, index).fill = PatternFill(fill_type="solid", fgColor="1F4E78")
        ws.cell(1, index).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for source_row in results:
        row_values = []
        for field in RESULT_FIELDS:
            if field == "home_goals_actual":
                value = source_row.get("_home_numeric")
            elif field == "away_goals_actual":
                value = source_row.get("_away_numeric")
            elif field == "total_goals_actual":
                value = source_row.get("_total_numeric")
            elif field in ("pre_match_features_used", "production_prediction_eligible"):
                value = _as_bool(source_row.get(field))
            else:
                value = source_row.get(field, "")
            row_values.append(value)
        ws.append(row_values)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.row_dimensions[1].height = 38
    widths = {
        "A": 16, "B": 13, "C": 23, "D": 24, "E": 18, "F": 24, "G": 24,
        "H": 18, "I": 18, "J": 18, "K": 19, "L": 23, "M": 44, "N": 22,
        "O": 17, "P": 17, "Q": 17, "R": 18, "S": 14, "T": 30, "U": 19,
        "V": 25, "W": 64,
    }
    for column, width in widths.items():
        ws.column_dimensions[column].width = width

    qa_ws = workbook.create_sheet("Historical Results QA")
    qa_ws.append(["Control", "Value"])
    qa_ws["A1"].comment = Comment("QA control applied to the separate historical post-kickoff results lane.", "Project Oracle")
    qa_ws["B1"].comment = Comment("Verified value from the current locked reporting-period artifacts.", "Project Oracle")
    for cell in qa_ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(fill_type="solid", fgColor="1F4E78")
    qa_rows = [
        ("QA status", qa["status"]),
        ("Report Period ID", qa["report_period_id"]),
        ("Window Start UTC", qa["window_start"]),
        ("Window End UTC", qa["window_end"]),
        ("Historical Candidate Rows", qa["candidate_rows"]),
        ("Historical Result Rows", qa["result_rows"]),
        ("Unique Fixture IDs", qa["unique_fixture_ids"]),
        ("Verified Final Results", qa["verified_actuals"]),
        ("Not Completed / No Final Result", qa["not_completed"]),
        ("Fixture ID Set SHA256", qa["fixture_id_set_sha256"]),
        ("Candidate Manifest SHA256", qa["candidate_manifest_sha256"]),
        ("Candidate CSV SHA256", qa["candidate_csv_sha256"]),
        ("Result Manifest SHA256", qa["result_manifest_sha256"]),
        ("Result CSV SHA256", qa["result_csv_sha256"]),
        ("Pre-Match Features Used", False),
        ("Production Prediction Eligible", False),
        ("Provider HTTP Attempts", qa["provider_attempts"]),
        ("Source", qa["source"]),
    ]
    for row in qa_rows:
        qa_ws.append(list(row))
    qa_ws.freeze_panes = "A2"
    qa_ws.column_dimensions["A"].width = 38
    qa_ws.column_dimensions["B"].width = 88
    qa_ws.auto_filter.ref = qa_ws.dimensions
    return qa
