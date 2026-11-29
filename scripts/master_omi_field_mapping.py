"""Canonical Master OMI current-row field mapping and identity guards."""
from __future__ import annotations

from typing import Any, Mapping

UNAVAILABLE = "UNAVAILABLE: NO_VERIFIED_SOURCE_VALUE"


def _text(value: Any) -> str:
    return str(value if value is not None else "").strip()


def _pair(home: Any, away: Any) -> str:
    h, a = _text(home), _text(away)
    if h and a and h.upper() != "UNAVAILABLE" and a.upper() != "UNAVAILABLE":
        return f"{h} vs {a}"
    return UNAVAILABLE


def _points_from_form(form: Any) -> int | None:
    sequence = "".join(ch for ch in _text(form).upper() if ch in "WDL")
    if len(sequence) != 5:
        return None
    return sum(3 if ch == "W" else 1 if ch == "D" else 0 for ch in sequence)


def _number(value: Any) -> float | None:
    if value is None or _text(value).upper() in {"", "UNAVAILABLE", "NONE", "N/A"}:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def validate_exact_fixture_identity(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
    team_state: Mapping[str, Any],
) -> None:
    """Fail closed if any fixture/team/league identity differs across source rows."""
    fields = (
        ("fixture_id", "fixture_id"),
        ("home_team", "home_team"),
        ("away_team", "away_team"),
        ("provider_home_id", "provider_home_id"),
        ("provider_away_id", "provider_away_id"),
        ("league_season_id", "league_season_id"),
    )
    for fixture_key, source_key in fields:
        expected = _text(fixture.get(fixture_key))
        if not expected:
            raise ValueError(f"Missing spine identity field {fixture_key}")
        for source_name, source in (("FootyStats MI", intelligence), ("Team State", team_state)):
            actual = _text(source.get(source_key))
            if actual != expected:
                raise ValueError(
                    f"{source_name} identity mismatch for Fixture ID "
                    f"{_text(fixture.get('fixture_id'))}: {source_key} "
                    f"expected={expected!r} actual={actual!r}"
                )


def current_summary_fields(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
    team_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Build the U:AE summaries as home-vs-away values from exact-ID source rows."""
    validate_exact_fixture_identity(fixture, intelligence, team_state)

    home_form = _text(intelligence.get("home_last5_form"))
    away_form = _text(intelligence.get("away_last5_form"))
    home_points = _points_from_form(home_form)
    away_points = _points_from_form(away_form)

    home_position = intelligence.get("fs_home_table_position")
    away_position = intelligence.get("fs_away_table_position")
    if home_position in (None, "", "UNAVAILABLE") or away_position in (None, "", "UNAVAILABLE"):
        league_position = UNAVAILABLE
    else:
        league_position = _pair(home_position, away_position)

    home_gf = team_state.get("home_last5_gf_m")
    away_gf = team_state.get("away_last5_gf_m")
    home_ga = team_state.get("home_last5_ga_m")
    away_ga = team_state.get("away_last5_ga_m")
    home_ppg = team_state.get("home_last5_ppg")
    away_ppg = team_state.get("away_last5_ppg")

    h2h_n = int(_number(intelligence.get("h2h_sample_n")) or 0)
    h2h_status = _text(intelligence.get("h2h_status"))
    h2h_summary = _text(intelligence.get("h2h_last5_summary"))
    if h2h_n <= 0 or h2h_status != "VERIFIED_PRE_KICKOFF" or not h2h_summary:
        h2h_summary = "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H"
    h2h_avg = intelligence.get("h2h_avg_goals")
    if h2h_n <= 0 or h2h_status != "VERIFIED_PRE_KICKOFF" or _number(h2h_avg) is None:
        h2h_avg = UNAVAILABLE

    home_pos = _text(home_position)
    away_pos = _text(away_position)
    if home_pos in {"", "UNAVAILABLE"}: home_pos = UNAVAILABLE
    if away_pos in {"", "UNAVAILABLE"}: away_pos = UNAVAILABLE

    if home_points is None or away_points is None:
        recent_points = "UNAVAILABLE: BOTH TEAMS NEED FIVE VERIFIED MATCHES"
    else:
        recent_points = f"{home_points} vs {away_points}"

    return {
        "Fixture Date": fixture.get("date", UNAVAILABLE),
        "League": _text(team_state.get("league_code")) or UNAVAILABLE,
        "Fixture": f"{_text(fixture.get('home_team'))} vs {_text(fixture.get('away_team'))}",
        "Recent Form (5)": _pair(home_form, away_form),
        "Recent Form Points (Last 5)": recent_points,
        "League Position": league_position,
        "Avg. Goals Scored (Last 5)": _pair(home_gf, away_gf),
        "Avg. Goals Conceded (Last 5)": _pair(home_ga, away_ga),
        "Avg. Points (Last 5)": _pair(home_ppg, away_ppg),
        # These three indices have a separate source-defined scale. Never invent or
        # substitute LTSS values where the original index source is not available.
        "Attacking Index": "UNAVAILABLE: SOURCE INDEX NOT PRESENT",
        "Defensive Index": "UNAVAILABLE: SOURCE INDEX NOT PRESENT",
        "TOTAL Index": "UNAVAILABLE: SOURCE INDEX NOT PRESENT",
        "H2H Last 5 Summary": h2h_summary,
        "H2H Avg Total Goals": h2h_avg,
        "Home League Position": home_pos,
        "Away League Position": away_pos,
        "FootyStats Home Last 5 Total Goals AVG": (
            _number(home_gf) + _number(home_ga)
            if _number(home_gf) is not None and _number(home_ga) is not None else UNAVAILABLE
        ),
        "FootyStats Away Last 5 Total Goals AVG": (
            _number(away_gf) + _number(away_ga)
            if _number(away_gf) is not None and _number(away_ga) is not None else UNAVAILABLE
        ),
    }


def prediction_release_gate(
    integration: Mapping[str, Any],
    manifest: Mapping[str, Any],
    spine_sha256: str,
    fixture_id_set_sha256: str,
    fixture_count: int,
    ledger_rows: list[Mapping[str, Any]],
) -> tuple[bool, str]:
    """Require same-generation V1.6 certification and explicit prediction provenance."""
    generation_ok = (
        integration.get("report_period_id") == manifest.get("report_period_id")
        and integration.get("source_generated_utc") == manifest.get("generated_utc")
        and integration.get("rolling_spine_sha256") == spine_sha256
        and integration.get("fixture_id_set_sha256") == fixture_id_set_sha256
        and int(integration.get("governed_fixture_rows") or 0) == fixture_count
    )
    if not integration.get("production_certification", False) or not generation_ok:
        return False, "UNAVAILABLE: V1.6 PRODUCTION NOT CERTIFIED FOR CURRENT FIXTURE GENERATION"

    required = (
        "prediction_timestamp", "data_cutoff_date", "feature_snapshot_id",
        "source_manifest_hash", "model_code_sha", "calibration_id",
    )
    for row in ledger_rows:
        if any(not _text(row.get(key)) for key in required):
            return False, "UNAVAILABLE: PREDICTION PROVENANCE INCOMPLETE"
        if _text(row.get("calibration_status")).upper() == "RAW_ONLY_UNVALIDATED":
            return False, "UNAVAILABLE: RAW UNVALIDATED PREDICTION"
    return True, ""
