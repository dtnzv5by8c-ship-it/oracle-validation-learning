"""Independent Team Attack / Defence Strength Index challenger.

This is a new research-only descriptive index. It is deliberately separate from
legacy LTSS_V1.1 (50-150), TFSI_V1.0 (0-100), and Oracle V1.6 production logic.
It uses only persisted exact-fixture pre-kickoff Team State and same-league
FootyStats two-year goal baselines. It performs no provider/API requests.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from scripts.master_omi_field_mapping import (
    _number,
    _parse_utc,
    _sample_ids,
    _text,
    _points_from_form,
    validate_exact_fixture_identity,
)

VERSION = "TADSI_V0.1"
METHOD_NOTE = (
    "TADSI_V0.1 research candidate only; not LTSS_V1.1, not TFSI_V1.0, "
    "not Oracle V1.6 and not betting eligible. Overall = 40% attack + 40% "
    "defence + 20% Last-5 form. Attack = 50 x blended team GF/M / same-side "
    "league 2Y GF/M; Defence = 50 x opposite-side league 2Y GF/M / blended "
    "team GA/M; both clipped to 0-100. Blended team rate = 60% overall Last-5 "
    "+ optional venue Last-5 component weighted up to 40% only when its metrics, "
    "sample IDs and cutoff pass; otherwise use overall Last-5 only. "
    "League-relative baseline score is 50. Candidate weights/formula have "
    "not been historically backtested or approved for production."
)

SOURCE_AUDIT_FIELDS = tuple(
    field
    for side in ("Home", "Away")
    for field in (
        f"{side} Last-5 Sample N",
        f"{side} Last-5 PPG",
        f"{side} Last-5 GF/M",
        f"{side} Last-5 GA/M",
        f"{side} Last-5 Source Fixture IDs",
        f"{side} Last-5 Cutoff UTC",
        f"{side} Venue Sample N",
        f"{side} Venue GF/M",
        f"{side} Venue GA/M",
        f"{side} Venue Source Fixture IDs",
        f"{side} Venue Cutoff UTC",
        f"{side} Venue Evidence Status",
        f"{side} Venue Component Weight",
    )
) + (
    "League 2Y Home Avg Goals",
    "League 2Y Away Avg Goals",
    "League 2Y Sample N",
    "League Baseline Source Fixture IDs",
    "League Baseline Source",
    "League Baseline Window Start UTC",
    "League Baseline Window End UTC",
    "League Baseline Retrieval UTC",
)


def _side_source_audit(
    label: str,
    values: dict[str, Any] | None,
    reason: str,
) -> dict[str, Any]:
    fields = (
        f"{label} Last-5 Sample N",
        f"{label} Last-5 PPG",
        f"{label} Last-5 GF/M",
        f"{label} Last-5 GA/M",
        f"{label} Last-5 Source Fixture IDs",
        f"{label} Last-5 Cutoff UTC",
        f"{label} Venue Sample N",
        f"{label} Venue GF/M",
        f"{label} Venue GA/M",
        f"{label} Venue Source Fixture IDs",
        f"{label} Venue Cutoff UTC",
        f"{label} Venue Evidence Status",
        f"{label} Venue Component Weight",
    )
    if values is None:
        return {field: reason for field in fields}
    return {
        f"{label} Last-5 Sample N": values["last5_n"],
        f"{label} Last-5 PPG": values["last5_ppg"],
        f"{label} Last-5 GF/M": values["last5_gf_m"],
        f"{label} Last-5 GA/M": values["last5_ga_m"],
        f"{label} Last-5 Source Fixture IDs": "|".join(values["last5_ids"]),
        f"{label} Last-5 Cutoff UTC": values["last5_cutoff"].isoformat(),
        f"{label} Venue Sample N": values["venue_n"] if values["venue_n"] is not None else "UNAVAILABLE",
        f"{label} Venue GF/M": values["venue_gf_raw"],
        f"{label} Venue GA/M": values["venue_ga_raw"],
        f"{label} Venue Source Fixture IDs": "|".join(values["venue_ids"]),
        f"{label} Venue Cutoff UTC": values["venue_cutoff"].isoformat() if values["venue_cutoff"] else "UNAVAILABLE",
        f"{label} Venue Evidence Status": values["venue_reason"],
        f"{label} Venue Component Weight": values["venue_weight"],
    }


def _integer(value: Any) -> int | None:
    number = _number(value)
    if number is None or not number.is_integer():
        return None
    return int(number)


def _side_inputs(
    side: str,
    team_state: Mapping[str, Any],
    kickoff: datetime,
) -> tuple[dict[str, Any] | None, str]:
    """Validate core Last-5 form; admit venue data only as an optional component."""
    if (
        _text(team_state.get("source_provider")) != "FootyStats"
        or _text(team_state.get("source_scope")) != "FootyStats league-matches exact team IDs"
    ):
        return None, "UNAVAILABLE: TEAM_STATE_PROVIDER_OR_SOURCE_SCOPE_NOT_VERIFIED"

    prefix = f"{side}_"
    n5 = _integer(team_state.get(prefix + "last5_n"))
    form = _text(team_state.get(prefix + "last5_form"))
    ids5 = _sample_ids(team_state.get(prefix + "last5_source_fixture_ids"))
    points = _points_from_form(form)
    stored_points = _integer(team_state.get(prefix + "last5_points"))
    ppg = _number(team_state.get(prefix + "last5_ppg"))
    gf5 = _number(team_state.get(prefix + "last5_gf_m"))
    ga5 = _number(team_state.get(prefix + "last5_ga_m"))
    last5_cutoff = _parse_utc(team_state.get(prefix + "last5_cutoff_utc"))

    shared_cutoffs = [
        _parse_utc(team_state.get("state_pit_cutoff_utc")),
        _parse_utc(team_state.get("state_max_time_utc")),
        _parse_utc(team_state.get("history_retrieved_utc")),
    ]
    if (
        n5 != 5 or points is None or stored_points != points
        or len(ids5) != 5 or len(set(ids5)) != 5
        or ppg is None or abs(ppg - points / 5.0) > 1e-6
        or gf5 is None or ga5 is None or gf5 < 0 or ga5 < 0
        or last5_cutoff is None or last5_cutoff >= kickoff
        or any(cutoff is None or cutoff >= kickoff for cutoff in shared_cutoffs)
    ):
        return None, f"UNAVAILABLE: {side.upper()}_LAST5_SOURCE_SAMPLE_OR_CUTOFF_INVALID"

    # Venue evidence is an optional enhancement. If its metric fields, sample
    # IDs, or cutoff do not pass, do not infer them; simply exclude this component.
    venue_n_raw = _integer(team_state.get(prefix + "venue_sample"))
    venue_ids = _sample_ids(team_state.get(prefix + "venue_source_fixture_ids"))
    venue_gf_raw = team_state.get(prefix + "venue_gf_m")
    venue_ga_raw = team_state.get(prefix + "venue_ga_m")
    venue_gf = _number(venue_gf_raw)
    venue_ga = _number(venue_ga_raw)
    venue_cutoff = _parse_utc(team_state.get(prefix + "venue_cutoff_utc"))
    venue_valid = bool(
        venue_n_raw is not None and 3 <= venue_n_raw <= 5
        and len(venue_ids) == venue_n_raw and len(set(venue_ids)) == venue_n_raw
        and venue_gf is not None and venue_ga is not None
        and venue_gf >= 0 and venue_ga >= 0
        and venue_cutoff is not None and venue_cutoff < kickoff
    )
    venue_weight = (
        0.40 * min(venue_n_raw / 5.0, 1.0)
        if venue_valid and venue_n_raw is not None else 0.0
    )
    venue_reason = (
        "VERIFIED"
        if venue_valid else
        "EXCLUDED: VENUE METRICS / SAMPLE / CUTOFF NOT FULLY VERIFIED"
    )

    return {
        "last5_n": n5,
        "last5_ppg": ppg,
        "last5_gf_m": gf5,
        "last5_ga_m": ga5,
        "last5_cutoff": last5_cutoff,
        "last5_ids": ids5,
        "venue_n": venue_n_raw,
        "venue_gf_m": venue_gf if venue_valid else None,
        "venue_ga_m": venue_ga if venue_valid else None,
        "venue_gf_raw": venue_gf_raw,
        "venue_ga_raw": venue_ga_raw,
        "venue_ids": venue_ids,
        "venue_cutoff": venue_cutoff,
        "venue_valid": venue_valid,
        "venue_reason": venue_reason,
        "venue_weight": venue_weight,
        "coverage_pct": round(60.0 + 100.0 * venue_weight, 1),
    }, ""


def team_strength_challenger_fields(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
    team_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Calculate the TADSI_V0.1 research-only attack/defence/form comparison."""
    output: dict[str, Any] = {
        "Version": VERSION,
        "Method / Formula": METHOD_NOTE,
        "Backtest Status": "NOT_BACKTESTED_RESEARCH_ONLY",
        "Oracle V1.6 Use": "NO",
        "Betting Eligibility": "NO",
    }
    source_audit = {field: "UNAVAILABLE: SOURCE_NOT_ADMITTED" for field in SOURCE_AUDIT_FIELDS}

    try:
        validate_exact_fixture_identity(fixture, intelligence, team_state)
    except ValueError:
        reason = "UNAVAILABLE: EXACT_FIXTURE_TEAM_OR_SEASON_IDENTITY_MISMATCH"
        return {
            **output,
            **{field: reason for field in SOURCE_AUDIT_FIELDS},
            "Home Attack Index (0-100)": reason,
            "Away Attack Index (0-100)": reason,
            "Home Defence Index (0-100)": reason,
            "Away Defence Index (0-100)": reason,
            "Home Form Index (0-100)": reason,
            "Away Form Index (0-100)": reason,
            "Home Overall Index (0-100)": reason,
            "Away Overall Index (0-100)": reason,
            "Home minus Away Overall Index": reason,
            "Home Input Coverage %": 0.0,
            "Away Input Coverage %": 0.0,
            "Status": "BLOCKED_IDENTITY",
            "As Of UTC": "UNAVAILABLE",
            "League Baseline Window Days": "UNAVAILABLE",
            "League Baseline Sample N": 0,
        }

    kickoff = _parse_utc(fixture.get("kickoff_utc"))
    if kickoff is None:
        reason = "UNAVAILABLE: FIXTURE_KICKOFF_NOT_VERIFIED"
        return {
            **output,
            **{field: reason for field in SOURCE_AUDIT_FIELDS},
            "Home Attack Index (0-100)": reason,
            "Away Attack Index (0-100)": reason,
            "Home Defence Index (0-100)": reason,
            "Away Defence Index (0-100)": reason,
            "Home Form Index (0-100)": reason,
            "Away Form Index (0-100)": reason,
            "Home Overall Index (0-100)": reason,
            "Away Overall Index (0-100)": reason,
            "Home minus Away Overall Index": reason,
            "Home Input Coverage %": 0.0,
            "Away Input Coverage %": 0.0,
            "Status": "BLOCKED_KICKOFF",
            "As Of UTC": "UNAVAILABLE",
            "League Baseline Window Days": "UNAVAILABLE",
            "League Baseline Sample N": 0,
        }

    home, home_reason = _side_inputs("home", team_state, kickoff)
    away, away_reason = _side_inputs("away", team_state, kickoff)
    source_audit.update(_side_source_audit("Home", home, home_reason))
    source_audit.update(_side_source_audit("Away", away, away_reason))

    baseline_home = _number(intelligence.get("league_2y_home_avg"))
    baseline_away = _number(intelligence.get("league_2y_away_avg"))
    baseline_n = _integer(intelligence.get("league_2y_sample_n"))
    baseline_ids = _sample_ids(intelligence.get("league_2y_source_fixture_ids"))
    baseline_source = _text(intelligence.get("goal_context_history_source"))
    window_start = _parse_utc(intelligence.get("goal_context_window_start_utc"))
    window_end = _parse_utc(intelligence.get("goal_context_window_end_utc"))
    history_retrieved = _parse_utc(intelligence.get("footystats_matches_retrieved_utc"))

    baseline_ok = bool(
        baseline_home is not None and baseline_home > 0
        and baseline_away is not None and baseline_away > 0
        and baseline_n is not None and baseline_n >= 30
        and len(baseline_ids) == baseline_n
        and len(set(baseline_ids)) == baseline_n
        and baseline_source == "FootyStats league-matches exact provider league/team/match IDs"
        and window_start is not None and window_end is not None
        and window_start < window_end and window_end <= kickoff
        and history_retrieved is not None and history_retrieved < kickoff
    )
    if not baseline_ok:
        baseline_reason = "UNAVAILABLE: SAME_LEAGUE_2Y_BASELINE_SAMPLE_OR_CHRONOLOGY_INVALID"
        for field in (
            "League 2Y Home Avg Goals", "League 2Y Away Avg Goals", "League 2Y Sample N",
            "League Baseline Source Fixture IDs", "League Baseline Source",
            "League Baseline Window Start UTC", "League Baseline Window End UTC",
            "League Baseline Retrieval UTC",
        ):
            source_audit[field] = baseline_reason
    else:
        baseline_reason = ""
        source_audit.update({
            "League 2Y Home Avg Goals": baseline_home,
            "League 2Y Away Avg Goals": baseline_away,
            "League 2Y Sample N": baseline_n,
            "League Baseline Source Fixture IDs": "|".join(baseline_ids),
            "League Baseline Source": baseline_source,
            "League Baseline Window Start UTC": window_start.isoformat(),
            "League Baseline Window End UTC": window_end.isoformat(),
            "League Baseline Retrieval UTC": history_retrieved.isoformat(),
        })

    as_of_values = [
        _parse_utc(team_state.get("history_retrieved_utc")),
        history_retrieved,
    ]
    as_of_values = [v for v in as_of_values if v is not None and v < kickoff]
    as_of = max(as_of_values).isoformat() if len(as_of_values) == 2 else "UNAVAILABLE: SOURCE_AS_OF_NOT_VERIFIED"
    window_days = (window_end - window_start).days if baseline_ok else "UNAVAILABLE"

    def build_side(
        values: dict[str, Any] | None,
        side: str,
    ) -> dict[str, Any]:
        if values is None or not baseline_ok:
            reason = baseline_reason or (home_reason if side == "home" else away_reason)
            return {
                "attack": "UNAVAILABLE: " + reason.split("UNAVAILABLE: ", 1)[-1],
                "defence": "UNAVAILABLE: " + reason.split("UNAVAILABLE: ", 1)[-1],
                "form": "UNAVAILABLE: " + reason.split("UNAVAILABLE: ", 1)[-1],
                "overall": "UNAVAILABLE: " + reason.split("UNAVAILABLE: ", 1)[-1],
            }
        venue_weight = values["venue_weight"]
        total_weight = 0.60 + venue_weight
        blended_gf = (
            0.60 * values["last5_gf_m"]
            + (venue_weight * values["venue_gf_m"] if venue_weight > 0 else 0.0)
        ) / total_weight
        blended_ga = (
            0.60 * values["last5_ga_m"]
            + (venue_weight * values["venue_ga_m"] if venue_weight > 0 else 0.0)
        ) / total_weight
        expected_goals_for = baseline_home if side == "home" else baseline_away
        expected_goals_against = baseline_away if side == "home" else baseline_home
        attack = max(0.0, min(100.0, 50.0 * blended_gf / expected_goals_for))
        defence = (
            100.0 if blended_ga == 0
            else max(0.0, min(100.0, 50.0 * expected_goals_against / blended_ga))
        )
        form = max(0.0, min(100.0, 100.0 * values["last5_ppg"] / 3.0))
        overall = 0.40 * attack + 0.40 * defence + 0.20 * form
        return {
            "attack": round(attack, 2),
            "defence": round(defence, 2),
            "form": round(form, 2),
            "overall": round(overall, 2),
        }

    home_scores = build_side(home, "home")
    away_scores = build_side(away, "away")
    pair_valid = all(
        isinstance(scores[key], (int, float))
        for scores in (home_scores, away_scores)
        for key in ("attack", "defence", "form", "overall")
    )
    if pair_valid:
        difference: float | str = round(home_scores["overall"] - away_scores["overall"], 2)
        status = (
            "COMPLETE_RESEARCH_ONLY"
            if home["venue_weight"] >= 0.399999 and away["venue_weight"] >= 0.399999
            else "PARTIAL_RESEARCH_ONLY"
        )
    else:
        difference = "UNAVAILABLE: BOTH_TEAM_COMPONENTS_REQUIRED"
        status = "BLOCKED_SOURCE_COVERAGE"

    return {
        **output,
        **source_audit,
        "Home Attack Index (0-100)": home_scores["attack"],
        "Away Attack Index (0-100)": away_scores["attack"],
        "Home Defence Index (0-100)": home_scores["defence"],
        "Away Defence Index (0-100)": away_scores["defence"],
        "Home Form Index (0-100)": home_scores["form"],
        "Away Form Index (0-100)": away_scores["form"],
        "Home Overall Index (0-100)": home_scores["overall"],
        "Away Overall Index (0-100)": away_scores["overall"],
        "Home minus Away Overall Index": difference,
        "Home Input Coverage %": home["coverage_pct"] if home else 0.0,
        "Away Input Coverage %": away["coverage_pct"] if away else 0.0,
        "Status": status,
        "As Of UTC": as_of,
        "League Baseline Window Days": window_days,
        "League Baseline Sample N": baseline_n if baseline_ok else 0,
    }
