"""Recovered Run 85 legacy index and evidence-risk methodology for Master OMI.

Source of method:
Oracle_Run85_Curated_Report_16-19_Oct_2026_CORRECTED.xlsx, Definitions rows
15, 19 and 22. The calculation is reporting-only and never feeds Oracle V1.6.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Mapping

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.comments import Comment

from scripts.master_omi_field_mapping import validate_exact_fixture_identity

QA_SHEET = "Evidence Risk QA"
EXPECTED_TEAM_STATE_SCOPE = "FootyStats league-matches exact team IDs"


def _text(value: Any) -> str:
    return str(value if value is not None else "").strip()


def _utc(value: Any) -> datetime | None:
    raw = _text(value)
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _sample_ids(value: Any) -> list[str]:
    return [item.strip() for item in _text(value).split("|") if item.strip()]


def _positive_int(value: Any) -> int | None:
    number = _number(value)
    if number is None or number <= 0 or not number.is_integer():
        return None
    return int(number)


def _verified_last5_side(
    fixture: Mapping[str, Any],
    state: Mapping[str, Any],
    side: str,
) -> tuple[bool, str, int, float | None, float | None]:
    kickoff = _utc(fixture.get("kickoff_utc"))
    if kickoff is None:
        return False, "FIXTURE_KICKOFF_INVALID", 0, None, None

    status = _text(state.get(f"{side}_history_status")).upper()
    n_value = _number(state.get(f"{side}_last5_n"))
    n = int(n_value) if n_value is not None and n_value.is_integer() else 0
    gf = _number(state.get(f"{side}_last5_gf_m"))
    ga = _number(state.get(f"{side}_last5_ga_m"))
    ids = _sample_ids(state.get(f"{side}_last5_source_fixture_ids"))
    cutoff = _utc(state.get(f"{side}_last5_cutoff_utc"))
    retrieved = _utc(state.get("history_retrieved_utc"))

    if status != "VERIFIED":
        return False, f"{side.upper()}_HISTORY_NOT_VERIFIED", n, gf, ga
    if n < 3 or n > 5:
        return False, f"{side.upper()}_LAST5_SAMPLE_OUTSIDE_3_TO_5:{n}", n, gf, ga
    if len(ids) != n or len(set(ids)) != n:
        return False, f"{side.upper()}_LAST5_FIXTURE_IDS_INVALID", n, gf, ga
    if gf is None or gf < 0 or ga is None or ga < 0:
        return False, f"{side.upper()}_LAST5_GOAL_AVERAGES_INVALID", n, gf, ga
    if cutoff is None or retrieved is None or not (cutoff < kickoff and retrieved < kickoff):
        return False, f"{side.upper()}_LAST5_SOURCE_NOT_STRICTLY_PRE_KICKOFF", n, gf, ga
    if _text(state.get("source_provider")) != "FootyStats":
        return False, f"{side.upper()}_HISTORY_SOURCE_NOT_FOOTYSTATS", n, gf, ga
    if _text(state.get("source_scope")) != EXPECTED_TEAM_STATE_SCOPE:
        return False, f"{side.upper()}_HISTORY_SCOPE_NOT_EXACT_TEAM_IDS", n, gf, ga
    return True, "VERIFIED", n, gf, ga


def _verified_league_baseline(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> tuple[float | None, str, dict[str, Any]]:
    kickoff = _utc(fixture.get("kickoff_utc"))
    if kickoff is None:
        return None, "FIXTURE_KICKOFF_INVALID", {}

    fixture_id = _text(fixture.get("fixture_id"))
    season = _text(fixture.get("league_season_id"))
    source_ids = _sample_ids(intelligence.get("latest_season_source_fixture_ids"))
    sample = _number(intelligence.get("latest_season_league_sample_n"))
    latest_total = _number(intelligence.get("latest_season_league_total_avg"))
    baseline_total = _number(intelligence.get("pre_fixture_league_goal_avg"))
    max_time = _utc(intelligence.get("footystats_max_time_utc"))
    retrieved = _utc(intelligence.get("footystats_matches_retrieved_utc"))

    if _text(intelligence.get("fixture_id")) != fixture_id:
        return None, "LEAGUE_BASELINE_FIXTURE_ID_MISMATCH", {}
    if _text(intelligence.get("league_season_id")) != season:
        return None, "LEAGUE_BASELINE_SEASON_ID_MISMATCH", {}
    if _text(intelligence.get("provider")) != "FootyStats":
        return None, "LEAGUE_BASELINE_PROVIDER_NOT_FOOTYSTATS", {}
    if (
        sample is None or sample <= 0 or not sample.is_integer()
        or len(source_ids) != int(sample)
        or len(set(source_ids)) != len(source_ids)
    ):
        return None, "LEAGUE_BASELINE_SAMPLE_OR_SOURCE_IDS_INVALID", {}
    if (
        baseline_total is None or baseline_total <= 0
        or latest_total is None or latest_total <= 0
        or not math.isclose(baseline_total, latest_total, rel_tol=1e-9, abs_tol=1e-9)
    ):
        return None, "PRE_FIXTURE_LEAGUE_GOAL_AVERAGE_INVALID_OR_INCONSISTENT", {}
    if max_time is None or retrieved is None or not (max_time < kickoff and retrieved < kickoff):
        return None, "LEAGUE_BASELINE_NOT_STRICTLY_PRE_KICKOFF", {}

    # Run 85 defines the baseline as average goals per team-match. The persisted
    # source field is average TOTAL goals per fixture, so divide by two teams.
    per_team_match = baseline_total / 2.0
    if not math.isfinite(per_team_match) or per_team_match <= 0:
        return None, "PRE_FIXTURE_LEAGUE_GOAL_BASELINE_PER_TEAM_INVALID", {}

    provenance = {
        "league_season_id": season,
        "sample_n": int(sample),
        "source_fixture_ids": source_ids,
        "max_time_utc": max_time.isoformat(),
        "retrieved_utc": retrieved.isoformat(),
        "source_total_goals_per_match": baseline_total,
        "source_goals_per_team_match": per_team_match,
    }
    return per_team_match, "VERIFIED_PRE_KICKOFF_LEAGUE_BASELINE", provenance


def _clip_index(value: float) -> float:
    return round(min(100.0, max(0.0, value)), 1)


def _side_risk(n: int, index_valid: bool, position: int | None) -> tuple[str, str]:
    # Recovered Run 85 thresholds: HIGH if <3 prior matches or no index;
    # MODERATE if <5 matches or standings unavailable; LOW only when all are met.
    if n < 3 or not index_valid:
        return "HIGH EVIDENCE RISK", "HIGH: fewer than three qualifying pre-fixture matches or no verified form index"
    if n < 5 or position is None:
        reason = "fewer than five qualifying pre-fixture matches" if n < 5 else "league position unavailable"
        return "MODERATE EVIDENCE RISK", f"MODERATE: {reason}"
    return "LOW EVIDENCE RISK", "LOW: at least five qualifying matches, verified form index and verified league position"


def build_legacy_evidence_metrics(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
    team_state: Mapping[str, Any],
    *,
    home_position: Any,
    away_position: Any,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return recovered AA:AC / AG:AJ fields and an auditable per-fixture risk QA row."""
    validate_exact_fixture_identity(fixture, intelligence, team_state)

    if _text(fixture.get("temporal_data_lane")) == "HISTORICAL_ACTUALS_ONLY":
        unavailable = "UNAVAILABLE: NO_PREMATCH_CAPTURE_AFTER_KICKOFF"
        fields = {
            "Attacking Index": unavailable,
            "Defensive Index": unavailable,
            "TOTAL Index": unavailable,
            "Home Evidence Risk": "HISTORICAL_ACTUALS_ONLY",
            "Away Evidence Risk": "HISTORICAL_ACTUALS_ONLY",
            "Home Risk Rationale": unavailable,
            "Away Risk Rationale": unavailable,
        }
        qa = {
            "Fixture ID": _text(fixture.get("fixture_id")),
            "Fixture Date": _text(fixture.get("date")),
            "League Season ID": _text(fixture.get("league_season_id")),
            "Fixture": f"{_text(fixture.get('home_team'))} vs {_text(fixture.get('away_team'))}",
            "Home Team ID": _text(fixture.get("provider_home_id")),
            "Away Team ID": _text(fixture.get("provider_away_id")),
            "Home Last-5 N": unavailable,
            "Away Last-5 N": unavailable,
            "Home League Position": unavailable,
            "Away League Position": unavailable,
            "Pre-Fixture League Avg Goals / Team-Match": unavailable,
            "Home Attacking Index": unavailable,
            "Home Defensive Index": unavailable,
            "Away Attacking Index": unavailable,
            "Away Defensive Index": unavailable,
            "Home Evidence Risk": "HISTORICAL_ACTUALS_ONLY",
            "Away Evidence Risk": "HISTORICAL_ACTUALS_ONLY",
            "H2H Sample N": unavailable,
            "H2H Status": "HISTORICAL_ACTUALS_ONLY",
            "Risk Profile %": unavailable,
            "Failed Evidence Checks": "NO_PREMATCH_CAPTURE_AFTER_KICKOFF",
            "Risk Profile Basis": unavailable,
            "Last-5 Source Status": unavailable,
            "League Baseline Status": unavailable,
            "League Baseline Sample N": unavailable,
            "League Baseline Source Fixture IDs": "",
            "League Baseline Max-Time UTC": "",
            "League Baseline Retrieved UTC": "",
            "Status": "HISTORICAL_ACTUALS_ONLY",
            "Reason": "NO_PREMATCH_CAPTURE_AFTER_KICKOFF",
        }
        return fields, qa

    kickoff = _utc(fixture.get("kickoff_utc"))
    if kickoff is None or _text(fixture.get("date")) != kickoff.date().isoformat():
        identity_valid = False
        identity_reason = "FIXTURE_DATE_OR_KICKOFF_IDENTITY_INVALID"
    else:
        identity_valid = True
        identity_reason = "EXACT_FIXTURE_TEAM_SEASON_DATE_IDENTITY"

    home_ok, home_reason, home_n, home_gf, home_ga = _verified_last5_side(
        fixture, team_state, "home"
    )
    away_ok, away_reason, away_n, away_gf, away_ga = _verified_last5_side(
        fixture, team_state, "away"
    )
    league_baseline, baseline_reason, baseline_provenance = _verified_league_baseline(
        fixture, intelligence
    )

    home_attack = home_defence = away_attack = away_defence = None
    if identity_valid and home_ok and away_ok and league_baseline is not None:
        home_attack = _clip_index(50.0 * float(home_gf) / league_baseline)
        away_attack = _clip_index(50.0 * float(away_gf) / league_baseline)
        # A verified zero goals-conceded average produces the clipped maximum.
        home_defence = 100.0 if float(home_ga) == 0 else _clip_index(
            50.0 * league_baseline / float(home_ga)
        )
        away_defence = 100.0 if float(away_ga) == 0 else _clip_index(
            50.0 * league_baseline / float(away_ga)
        )

    home_index_valid = home_attack is not None and home_defence is not None
    away_index_valid = away_attack is not None and away_defence is not None
    home_total = round(home_attack + home_defence, 2) if home_index_valid else None
    away_total = round(away_attack + away_defence, 2) if away_index_valid else None

    home_rank = _positive_int(home_position)
    away_rank = _positive_int(away_position)
    home_risk, home_risk_reason = _side_risk(home_n, home_index_valid, home_rank)
    away_risk, away_risk_reason = _side_risk(away_n, away_index_valid, away_rank)

    home_attack_label = f"{home_attack:.1f}" if home_attack is not None else "UNAVAILABLE"
    away_attack_label = f"{away_attack:.1f}" if away_attack is not None else "UNAVAILABLE"
    home_defence_label = f"{home_defence:.1f}" if home_defence is not None else "UNAVAILABLE"
    away_defence_label = f"{away_defence:.1f}" if away_defence is not None else "UNAVAILABLE"
    home_total_label = f"{home_total:.2f}" if home_total is not None else "UNAVAILABLE"
    away_total_label = f"{away_total:.2f}" if away_total is not None else "UNAVAILABLE"

    home_rationale = (
        f"Pre-fixture history={home_n}/5; "
        f"index evidence={'DERIVED_LAST5_VS_LEAGUE_BASELINE' if home_index_valid else 'UNAVAILABLE'}; "
        f"league position={home_rank if home_rank is not None else 'UNVERIFIED'}. "
        "This measures evidence coverage, not outcome safety."
    )
    away_rationale = (
        f"Pre-fixture history={away_n}/5; "
        f"index evidence={'DERIVED_LAST5_VS_LEAGUE_BASELINE' if away_index_valid else 'UNAVAILABLE'}; "
        f"league position={away_rank if away_rank is not None else 'UNVERIFIED'}. "
        "This measures evidence coverage, not outcome safety."
    )

    fields = {
        "Attacking Index": f"{home_attack_label} vs {away_attack_label}",
        "Defensive Index": f"{home_defence_label} vs {away_defence_label}",
        "TOTAL Index": f"{home_total_label} vs {away_total_label}",
        "Home Evidence Risk": home_risk,
        "Away Evidence Risk": away_risk,
        "Home Risk Rationale": home_rationale,
        "Away Risk Rationale": away_rationale,
    }

    h2h_n_value = _number(intelligence.get("h2h_sample_n"))
    h2h_n = int(h2h_n_value) if h2h_n_value is not None and h2h_n_value.is_integer() else 0
    h2h_ids = _sample_ids(intelligence.get("h2h_source_fixture_ids"))
    h2h_last = _utc(intelligence.get("h2h_last_meeting_utc"))
    h2h_valid = bool(
        _text(intelligence.get("h2h_status")) == "VERIFIED_PRE_KICKOFF"
        and h2h_n > 0
        and len(h2h_ids) == h2h_n
        and len(set(h2h_ids)) == len(h2h_ids)
        and h2h_last is not None
        and kickoff is not None
        and h2h_last < kickoff
    )
    checks = [
        ("fixture_identity_and_date", identity_valid),
        ("home_last5_history", home_ok and home_n == 5),
        ("away_last5_history", away_ok and away_n == 5),
        ("both_league_positions", home_rank is not None and away_rank is not None),
        ("both_indices_derived", home_index_valid and away_index_valid),
        ("at_least_one_verified_h2h", h2h_valid),
    ]
    failures = [name for name, passed in checks if not passed]
    risk_profile_pct = round(100.0 * len(failures) / len(checks), 1)
    qa = {
        "Fixture ID": _text(fixture.get("fixture_id")),
        "Fixture Date": _text(fixture.get("date")),
        "League Season ID": _text(fixture.get("league_season_id")),
        "Fixture": f"{_text(fixture.get('home_team'))} vs {_text(fixture.get('away_team'))}",
        "Home Team ID": _text(fixture.get("provider_home_id")),
        "Away Team ID": _text(fixture.get("provider_away_id")),
        "Home Last-5 N": home_n,
        "Away Last-5 N": away_n,
        "Home League Position": home_rank if home_rank is not None else "UNVERIFIED",
        "Away League Position": away_rank if away_rank is not None else "UNVERIFIED",
        "Pre-Fixture League Avg Goals / Team-Match": league_baseline if league_baseline is not None else baseline_reason,
        "Home Attacking Index": home_attack if home_attack is not None else home_reason if not home_ok else baseline_reason,
        "Home Defensive Index": home_defence if home_defence is not None else home_reason if not home_ok else baseline_reason,
        "Away Attacking Index": away_attack if away_attack is not None else away_reason if not away_ok else baseline_reason,
        "Away Defensive Index": away_defence if away_defence is not None else away_reason if not away_ok else baseline_reason,
        "Home Evidence Risk": home_risk,
        "Away Evidence Risk": away_risk,
        "H2H Sample N": h2h_n,
        "H2H Status": "VERIFIED_PRE_KICKOFF" if h2h_valid else "UNAVAILABLE_OR_UNVERIFIED",
        "Risk Profile %": risk_profile_pct,
        "Failed Evidence Checks": "|".join(failures),
        "Risk Profile Basis": "100 × failed/incomplete checks / 6: fixture identity/date; home Last-5; away Last-5; both league positions; both indices; at least one verified H2H meeting.",
        "Last-5 Source Status": f"Home={home_reason}; Away={away_reason}",
        "League Baseline Status": baseline_reason,
        "League Baseline Sample N": baseline_provenance.get("sample_n", 0),
        "League Baseline Source Fixture IDs": "|".join(baseline_provenance.get("source_fixture_ids", [])),
        "League Baseline Max-Time UTC": baseline_provenance.get("max_time_utc", ""),
        "League Baseline Retrieved UTC": baseline_provenance.get("retrieved_utc", ""),
        "Status": "VERIFIED" if identity_valid and home_index_valid and away_index_valid else "BLOCKED",
    }
    return fields, qa


def write_evidence_risk_qa_sheet(workbook, rows: list[Mapping[str, Any]]) -> None:
    """Write the recovered Run 85 fixture-level risk score and provenance outside CURRENT."""
    if QA_SHEET in workbook.sheetnames:
        del workbook[QA_SHEET]
    ws = workbook.create_sheet(QA_SHEET)
    headers = [
        "Fixture ID", "Fixture Date", "League Season ID", "Fixture", "Home Team ID", "Away Team ID",
        "Home Last-5 N", "Away Last-5 N", "Home League Position", "Away League Position",
        "Pre-Fixture League Avg Goals / Team-Match", "Home Attacking Index", "Home Defensive Index",
        "Away Attacking Index", "Away Defensive Index", "Home Evidence Risk", "Away Evidence Risk",
        "H2H Sample N", "H2H Status", "Risk Profile %", "Failed Evidence Checks", "Risk Profile Basis",
        "Last-5 Source Status", "League Baseline Status", "League Baseline Sample N",
        "League Baseline Source Fixture IDs", "League Baseline Max-Time UTC", "League Baseline Retrieved UTC",
        "Status",
    ]
    for col, heading in enumerate(headers, 1):
        cell = ws.cell(1, col, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.comment = Comment("Recovered Run 85 definition; report-only evidence coverage, not an outcome probability.", "Project Oracle")
    for row in rows:
        ws.append([row.get(h, "") for h in headers])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{ws.cell(1, len(headers)).column_letter}{ws.max_row}"
    ws.sheet_view.showGridLines = False
    widths = [15, 13, 15, 34, 14, 14, 12, 12, 14, 14, 24, 16, 16, 16, 16, 23, 23, 12, 24, 14, 44, 84, 54, 44, 18, 80, 26, 26, 16]
    for col, width in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, col).column_letter].width = width
    ws.row_dimensions[1].height = 42
