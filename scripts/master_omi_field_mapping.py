"""Canonical Master OMI current-row field mapping and identity guards."""
from __future__ import annotations

from datetime import datetime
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
    tokens = _text(form).upper().split()
    if len(tokens) != 5 or any(token not in {"W","D","L"} for token in tokens):
        return None
    return sum(3 if token == "W" else 1 if token == "D" else 0 for token in tokens)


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


def footystats_goal_context_fields(intelligence: Mapping[str, Any]) -> dict[str, Any]:
    """Map empirical same-league history and point-in-time baselines to OMI headings.

    Every rate is calculated from exact provider league-match IDs strictly before
    the target kickoff. Research-only consensus fields remain unavailable until a
    governed formula is locked.
    """
    n=int(_number(intelligence.get("league_2y_sample_n")) or 0)
    history_source=_text(intelligence.get("goal_context_history_source"))
    history_start=_text(intelligence.get("goal_context_window_start_utc"))
    history_end=_text(intelligence.get("goal_context_window_end_utc"))
    history_ok=bool(n>0 and history_source and history_start and history_end)

    mapping={
        "FootyStats League Avg Home Goals (2Y)":"league_2y_home_avg",
        "FootyStats League Avg Away Goals (2Y)":"league_2y_away_avg",
        "FootyStats League Avg Total Goals (2Y)":"league_2y_total_avg",
        "FootyStats League Sample N (2Y)":"league_2y_sample_n",
        "FootyStats Pre-Fixture League Goal Avg":"pre_fixture_league_goal_avg",
        "FootyStats Current vs 2Y Goal Environment %":"current_vs_2y_goal_environment_pct",
        "FootyStats Current vs Prior-Year Same-Month %":"current_vs_prior_year_same_month_pct",
        "FootyStats Latest Season League Home Avg Goals":"latest_season_league_home_avg",
        "FootyStats Latest Season League Away Avg Goals":"latest_season_league_away_avg",
        "FootyStats Latest Season League Total Avg Goals":"latest_season_league_total_avg",
        "FootyStats Latest Season League Sample N":"latest_season_league_sample_n",
        "FootyStats Historical Goal Consensus":"historical_goal_consensus",
        "FootyStats Historical Consensus Spread":"historical_consensus_spread",
        "FootyStats Historical Consensus Strength":"historical_consensus_strength",
        "FootyStats Potential Total Goals Research Range":"potential_total_goals_research_range",
        "FootyStats Historical Goal Evidence Quality":"historical_goal_evidence_quality",
        "FootyStats Goal Signal":"historical_goal_consensus",
        "FootyStats Signal Quality":"historical_goal_evidence_quality",
        "FootyStats Evidence Label":"goal_context_history_source",
        "Prior-Year Same-Month Home Avg Goals":"prior_year_same_month_home_avg",
        "Prior-Year Same-Month Away Avg Goals":"prior_year_same_month_away_avg",
        "Prior-Year Same-Month Total Goals":"prior_year_same_month_total_avg",
        "Prior-Year Same-Month Sample N":"prior_year_same_month_sample_n",
        "Pre-Fixture League Goal Avg":"pre_fixture_league_goal_avg",
        "Current vs 2Y Goal Environment %":"current_vs_2y_goal_environment_pct",
        "Current vs Prior-Year Same-Month %":"current_vs_prior_year_same_month_pct",
        "Home Historical Home Scoring Avg":"home_historical_home_scoring_avg",
        "Home Historical Home Conceding Avg":"home_historical_home_conceding_avg",
        "Away Historical Away Scoring Avg":"away_historical_away_scoring_avg",
        "Away Historical Away Conceding Avg":"away_historical_away_conceding_avg",
        "Historical Goal Consensus":"historical_goal_consensus",
        "Historical Consensus Spread":"historical_consensus_spread",
        "Historical Consensus Strength":"historical_consensus_strength",
        "Potential Total Goals Research Range":"potential_total_goals_research_range",
        "Historical Goal Evidence Quality":"historical_goal_evidence_quality",
        "Latest Season League Home Avg Goals":"latest_season_league_home_avg",
        "Latest Season League Away Avg Goals":"latest_season_league_away_avg",
        "Latest Season League Total Avg Goals":"latest_season_league_total_avg",
        "Latest Season League Sample N":"latest_season_league_sample_n",
        "Latest Season Home Team Home Scoring Avg":"latest_season_home_team_home_scoring_avg",
        "Latest Season Home Team Home Conceding Avg":"latest_season_home_team_home_conceding_avg",
        "Latest Season Away Team Away Scoring Avg":"latest_season_away_team_away_scoring_avg",
        "Latest Season Away Team Away Conceding Avg":"latest_season_away_team_away_conceding_avg",
        "Latest Season vs 2Y Goal Environment %":"latest_season_vs_2y_goal_environment_pct",
        "Goal Context Direction":"goal_context_direction",
        "Goal Context Confidence":"goal_context_confidence",
        "FootyStats History Cutoff UTC":"goal_context_window_end_utc",
        "FootyStats Pre-Match Avg Goals (Empirical)":"league_2y_total_avg",
        "FootyStats Pre-Match BTTS % (Empirical)":"league_2y_btts_pct",
        "FootyStats Pre-Match O0.5 %":"league_2y_over05_pct",
        "FootyStats Pre-Match O1.5 % (Empirical)":"league_2y_over15_pct",
        "FootyStats Pre-Match O2.5 % (Empirical)":"league_2y_over25_pct",
        "FootyStats Pre-Match O3.5 %":"league_2y_over35_pct",
        "FootyStats Pre-Match O4.5 %":"league_2y_over45_pct",
        "FootyStats Pre-Match U1.5 % (Derived)":"league_2y_under15_pct",
        "FootyStats Pre-Match U2.5 % (Derived)":"league_2y_under25_pct",
        "FootyStats Pre-Match U3.5 %":"league_2y_under35_pct",
        "FootyStats Pre-Match U4.5 % (Empirical)":"league_2y_under45_pct",
    }
    output={}
    for heading,source_key in mapping.items():
        value=intelligence.get(source_key)
        if value in (None,""):
            output[heading]=UNAVAILABLE
        elif isinstance(value,str) and value.startswith("UNAVAILABLE"):
            output[heading]=value
        else:
            number=_number(value)
            output[heading]=number if number is not None else value

    # Under 1.5 / Under 2.5 are explicit complements of the empirical
    # Over 1.5 / Over 2.5 fields, preserving the locked derived-field semantics.
    for under_heading,over_heading in (
        ("FootyStats Pre-Match U1.5 % (Derived)","FootyStats Pre-Match O1.5 % (Empirical)"),
        ("FootyStats Pre-Match U2.5 % (Derived)","FootyStats Pre-Match O2.5 % (Empirical)"),
    ):
        over_value=output.get(over_heading)
        output[under_heading]=(
            100.0-float(over_value)
            if isinstance(over_value,(int,float))
            else "UNAVAILABLE: EMPIRICAL OVER VALUE REQUIRED"
        )

    # Context data completeness is descriptive; it never confers production or
    # betting eligibility and does not turn research-only metrics into signals.
    if history_ok:
        output["FootyStats Evidence Label"]="DIRECT_PROVIDER_2Y_PREMATCH_MATCH_HISTORY"
    else:
        output["FootyStats Evidence Label"]="UNAVAILABLE: HISTORICAL_MATCH_SAMPLE_MISSING"
    output["FootyStats Goal Signal"]="UNAVAILABLE: RESEARCH_ONLY_SIGNAL_FORMULA_NOT_LOCKED"
    output["FootyStats Signal Quality"]="UNAVAILABLE: RESEARCH_ONLY_QUALITY_RULE_NOT_LOCKED"
    output["FootyStats Historical Goal Consensus"]="UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED"
    output["FootyStats Historical Consensus Spread"]="UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED"
    output["FootyStats Historical Consensus Strength"]="UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED"
    output["FootyStats Potential Total Goals Research Range"]="UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED"
    output["FootyStats Historical Goal Evidence Quality"]="UNAVAILABLE: RESEARCH_ONLY_QA_RULE_NOT_LOCKED"
    return output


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
    home_position_status = _text(intelligence.get("fs_home_table_position_status"))
    away_position_status = _text(intelligence.get("fs_away_table_position_status"))
    if (
        home_position in (None, "", "UNAVAILABLE")
        or away_position in (None, "", "UNAVAILABLE")
        or home_position_status != "DIRECT_PROVIDER"
        or away_position_status != "DIRECT_PROVIDER"
    ):
        league_position = UNAVAILABLE
        league_table_status = "UNAVAILABLE_OR_UNVERIFIED_PROVIDER_TABLE_POSITION"
    else:
        league_position = _pair(home_position, away_position)
        league_table_status = "VERIFIED_PRE_KICKOFF_PROVIDER_SNAPSHOT"

    home_gf = team_state.get("home_last5_gf_m")
    away_gf = team_state.get("away_last5_gf_m")
    home_ga = team_state.get("home_last5_ga_m")
    away_ga = team_state.get("away_last5_ga_m")
    home_ppg = team_state.get("home_last5_ppg")
    away_ppg = team_state.get("away_last5_ppg")

    h2h_n = int(_number(intelligence.get("h2h_sample_n")) or 0)
    h2h_status = _text(intelligence.get("h2h_status"))
    h2h_summary = _text(intelligence.get("h2h_last5_summary"))
    h2h_has_data = h2h_n>0 and h2h_status=="VERIFIED_PRE_KICKOFF"
    if not h2h_has_data or not h2h_summary:
        h2h_summary = "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H"
    h2h_avg = _number(intelligence.get("h2h_avg_goals"))
    h2h_home_avg = _number(intelligence.get("h2h_current_home_avg_goals"))
    h2h_away_avg = _number(intelligence.get("h2h_current_away_avg_goals"))
    h2h_window = _text(intelligence.get("h2h_available_history_window"))
    h2h_trend = _text(intelligence.get("h2h_goal_trend"))
    if not h2h_has_data or h2h_avg is None:
        h2h_avg = UNAVAILABLE
    if not h2h_has_data or h2h_home_avg is None:
        h2h_home_avg = UNAVAILABLE
    if not h2h_has_data or h2h_away_avg is None:
        h2h_away_avg = UNAVAILABLE
    if not h2h_has_data or not h2h_window:
        h2h_window = "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H"
    if not h2h_has_data or not h2h_trend:
        h2h_trend = "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H"

    home_pos = _text(home_position)
    away_pos = _text(away_position)
    if home_pos in {"", "UNAVAILABLE"}: home_pos = UNAVAILABLE
    if away_pos in {"", "UNAVAILABLE"}: away_pos = UNAVAILABLE

    if home_points is None or away_points is None:
        recent_points = "UNAVAILABLE: BOTH TEAMS NEED FIVE VERIFIED MATCHES"
    else:
        recent_points = f"{home_points} vs {away_points}"

    return {
        **footystats_empirical_fields(fixture,intelligence),
        **footystats_provider_xg_fields(fixture,intelligence),
        **footystats_goal_context_fields(intelligence),
        "Fixture Date": fixture.get("date", UNAVAILABLE),
        "League": _text(team_state.get("league_code")) or UNAVAILABLE,
        "Fixture": f"{_text(fixture.get('home_team'))} vs {_text(fixture.get('away_team'))}",
        "Recent Form (5)": _pair(home_form, away_form),
        "Recent Form Points (Last 5)": recent_points,
        "League Position": league_position,
        "League Table Status": league_table_status,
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
        "H2H Available History Window": h2h_window,
        "H2H Current Home Avg Goals": h2h_home_avg,
        "H2H Current Away Avg Goals": h2h_away_avg,
        "H2H Avg Total Goals (2Y Available)": h2h_avg,
        "H2H Sample N (2Y Available)": h2h_n if h2h_has_data else 0,
        "H2H Goal Trend": h2h_trend,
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


def _field_direct_value(
    intelligence: Mapping[str, Any],
    fixture: Mapping[str, Any],
    side: str,
    metric: str,
) -> float | None:
    """Read a single direct FootyStats metric only when source/team/PIT lineage passes."""
    prefix="home_" if side=="home" else "away_"
    expected_team_id=_text(fixture.get("provider_home_id" if side=="home" else "provider_away_id"))
    field=f"fs_{prefix}{metric}"
    value=_number(intelligence.get(field))
    status=_text(intelligence.get(field+"_status"))
    source_key=_text(intelligence.get(field+"_source_key"))
    source_team_id=_text(intelligence.get(field+"_provider_team_id"))
    source_cutoff=_text(intelligence.get(field+"_snapshot_cutoff_utc"))
    source_retrieved=_text(intelligence.get(field+"_snapshot_retrieved_utc"))
    kickoff=_text(fixture.get("kickoff_utc"))
    cutoff_dt=None
    retrieved_dt=None
    kickoff_dt=None
    try:
        cutoff_dt=datetime.fromisoformat(source_cutoff.replace("Z","+00:00"))
        retrieved_dt=datetime.fromisoformat(source_retrieved.replace("Z","+00:00"))
        kickoff_dt=datetime.fromisoformat(kickoff.replace("Z","+00:00"))
        if any(x.tzinfo is None or x.utcoffset() is None for x in (cutoff_dt,retrieved_dt,kickoff_dt)):
            return None
    except (TypeError,ValueError):
        return None
    if (
        value is None
        or status!="DIRECT_PROVIDER"
        or not source_key
        or not expected_team_id
        or source_team_id!=expected_team_id
        or retrieved_dt<cutoff_dt
        or cutoff_dt>=kickoff_dt
        or retrieved_dt>=kickoff_dt
    ):
        return None
    return value


def footystats_empirical_fields(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> dict[str, Any]:
    """Build canonical empirical fields from direct, same-fixture FootyStats values.

    These are descriptive empirical rates, never Oracle probabilities. Fields that
    require a fixture-level market prediction remain unavailable rather than being
    inferred from team-season averages.
    """
    metrics={
        "home_avg_goals":_field_direct_value(intelligence,fixture,"home","avg_goals"),
        "away_avg_goals":_field_direct_value(intelligence,fixture,"away","avg_goals"),
        "home_btts":_field_direct_value(intelligence,fixture,"home","btts_pct"),
        "away_btts":_field_direct_value(intelligence,fixture,"away","btts_pct"),
        "home_o15":_field_direct_value(intelligence,fixture,"home","over15_pct"),
        "away_o15":_field_direct_value(intelligence,fixture,"away","over15_pct"),
        "home_o25":_field_direct_value(intelligence,fixture,"home","over25_pct"),
        "away_o25":_field_direct_value(intelligence,fixture,"away","over25_pct"),
        "home_u45":_field_direct_value(intelligence,fixture,"home","under45_pct"),
        "away_u45":_field_direct_value(intelligence,fixture,"away","under45_pct"),
    }

    def mean_pair(left: str, right: str) -> float | str:
        a,b=metrics[left],metrics[right]
        return (a+b)/2 if a is not None and b is not None else "UNAVAILABLE: BOTH TEAM-SIDE VALUES REQUIRED"

    o15=mean_pair("home_o15","away_o15")
    o25=mean_pair("home_o25","away_o25")

    def complement(value: float | str) -> float | str:
        return 100.0-float(value) if isinstance(value,(int,float)) else "UNAVAILABLE: EMPIRICAL OVER VALUE REQUIRED"

    return {
        "FootyStats Pre-Match Avg Goals (Empirical)":mean_pair("home_avg_goals","away_avg_goals"),
        "FootyStats Pre-Match BTTS % (Empirical)":mean_pair("home_btts","away_btts"),
        "FootyStats Pre-Match O1.5 % (Empirical)":o15,
        "FootyStats Pre-Match O2.5 % (Empirical)":o25,
        "FootyStats Pre-Match U1.5 % (Derived)":complement(o15),
        "FootyStats Pre-Match U2.5 % (Derived)":complement(o25),
        "FootyStats Pre-Match U4.5 % (Empirical)":mean_pair("home_u45","away_u45"),
        "FootyStats Pre-Match O0.5 %":"UNAVAILABLE: NO_FIXTURE_LEVEL_PROVIDER_VALUE",
        "FootyStats Pre-Match O3.5 %":"UNAVAILABLE: NO_FIXTURE_LEVEL_PROVIDER_VALUE",
        "FootyStats Pre-Match O4.5 %":"UNAVAILABLE: NO_FIXTURE_LEVEL_PROVIDER_VALUE",
        "FootyStats Pre-Match U3.5 %":"UNAVAILABLE: NO_FIXTURE_LEVEL_PROVIDER_VALUE",
        "FootyStats Home Win % (Provider)":"UNAVAILABLE: NO_FIXTURE_LEVEL_PROVIDER_MARKET_PROBABILITY",
        "FootyStats Draw % (Provider)":"UNAVAILABLE: NO_FIXTURE_LEVEL_PROVIDER_MARKET_PROBABILITY",
        "FootyStats Away Win % (Provider)":"UNAVAILABLE: NO_FIXTURE_LEVEL_PROVIDER_MARKET_PROBABILITY",
        "FootyStats Home Prediction Risk %":"UNAVAILABLE: NO_VERIFIED_FIXTURE_RISK_PERCENTAGE",
        "FootyStats Away Prediction Risk %":"UNAVAILABLE: NO_VERIFIED_FIXTURE_RISK_PERCENTAGE",
    }


def footystats_provider_xg_fields(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> dict[str, Any]:
    """Expose point-in-time team-season xG averages without granting model eligibility."""
    home_for=_field_direct_value(intelligence,fixture,"home","xg_for_avg")
    away_for=_field_direct_value(intelligence,fixture,"away","xg_for_avg")
    home_against=_field_direct_value(intelligence,fixture,"home","xg_against_avg")
    away_against=_field_direct_value(intelligence,fixture,"away","xg_against_avg")
    all_direct=all(x is not None for x in (home_for,away_for,home_against,away_against))
    status="VERIFIED_PRE_KICKOFF_TEAM_SEASON_SNAPSHOT" if all_direct else "UNAVAILABLE_OR_UNVERIFIED_PROVIDER_XG"
    return {
        "FootyStats Home xG For AVG (Provider)":home_for if home_for is not None else "UNAVAILABLE: PROVIDER XG FOR AVG MISSING",
        "FootyStats Away xG For AVG (Provider)":away_for if away_for is not None else "UNAVAILABLE: PROVIDER XG FOR AVG MISSING",
        "FootyStats Total xG AVG (Provider)":"UNAVAILABLE: NO VERIFIED FIXTURE-LEVEL COMBINED XG FIELD",
        "FootyStats Pre-Match Home xG Audit":"UNAVAILABLE: TEAM-SEASON AVG IS NOT FIXTURE XG",
        "FootyStats Pre-Match Away xG Audit":"UNAVAILABLE: TEAM-SEASON AVG IS NOT FIXTURE XG",
        "FootyStats Pre-Match Total xG Audit":"UNAVAILABLE: TEAM-SEASON AVG IS NOT FIXTURE XG",
        "FootyStats xG Temporal Provenance Status":status,
        "FootyStats xG Prediction Use Status":"RESEARCH_ONLY_NOT_USED_IN_ORACLE_V1_6",
        "FootyStats xG Betting Eligibility":"NO",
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
