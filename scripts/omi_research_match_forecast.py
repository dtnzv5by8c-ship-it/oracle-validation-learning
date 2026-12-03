"""Research-only shrunk-Poisson scoreline forecast for Master OMI CURRENT.

This module never changes Oracle V1.6. It accepts only same-generation, exact-ID,
strictly pre-kickoff fixture/team/intelligence rows. Probabilities are uncalibrated
research estimates until a sufficiently large prospective/chronological OOS
evaluation passes.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import math
from typing import Any, Mapping


MODEL_VERSION = "OMI_SHRUNK_POISSON_SCORELINE_V0.1"
MODEL_STATUS = "EXPERIMENTAL_UNCALIBRATED"
LOW_GOALS_MAX = 2  # LOW = 0-2; HIGH = 3+ (Over/Under 2.5 boundary)
HEADINGS = (
    "Research Predicted Total Goals",
    "Research Total Goals Probability %",
    "Research Predicted Match Outcome",
    "Research Match Outcome Probability %",
    "Research Scoring Profile",
    "Research Scoring Profile Probability %",
)
PRIOR_STRENGTH = 5.0
H2H_PRIOR_STRENGTH = 8.0


def _number(row: Mapping[str, Any], key: str) -> float | None:
    value = row.get(key)
    if value in (None, ""):
        return None
    if isinstance(value, str) and value.strip().upper().startswith(
        ("UNAVAILABLE", "UNVERIFIED", "PENDING", "NOT AVAILABLE", "ERROR")
    ):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None


def _timestamp(value: Any) -> datetime | None:
    if value in (None, ""):
        return None
    try:
        result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if result.tzinfo is None or result.utcoffset() is None:
        return None
    return result.astimezone(timezone.utc)


def _pre_kickoff(row: Mapping[str, Any], field: str, kickoff: datetime) -> bool:
    value = _timestamp(row.get(field))
    return value is not None and value < kickoff


def _shrink(rate: float, sample_n: float, league_rate: float) -> float:
    """Empirical Bayes-style shrinkage of a small sample toward its league mean."""
    n = max(0.0, float(sample_n))
    return (n * rate + PRIOR_STRENGTH * league_rate) / (n + PRIOR_STRENGTH)


def _blend_league_baseline(
    current_value: float, current_n: float, long_value: float, long_n: float
) -> float:
    """Current-season league rate with a modest 2Y anchor to stabilise small seasons."""
    # The 2Y reference contributes an equivalent 30-match prior; the current
    # season estimate remains dominant once it has a meaningful sample.
    weight = max(0.0, current_n) / (max(0.0, current_n) + 30.0)
    return weight * current_value + (1.0 - weight) * long_value


def _team_rate(
    team_state: Mapping[str, Any],
    *,
    side: str,
    metric: str,
    league_baseline: float,
) -> float | None:
    """Combine venue rate, Last-5 and Last-3, with separate sample shrinkage."""
    if side not in ("home", "away") or metric not in ("gf", "ga"):
        raise ValueError("Invalid side/metric")
    venue_key = f"{side}_venue_{metric}_m"
    last5_key = f"{side}_last5_{metric}_m"
    last3_key = f"{side}_last3_{metric}_m"
    venue_n_key = f"{side}_venue_sample"
    last5_n_key = f"{side}_last5_n"
    last3_n_key = f"{side}_last3_n"

    venue = _number(team_state, venue_key)
    last5 = _number(team_state, last5_key)
    last3 = _number(team_state, last3_key)
    venue_n = _number(team_state, venue_n_key)
    last5_n = _number(team_state, last5_n_key)
    last3_n = _number(team_state, last3_n_key)
    if any(x is None or x < 3 for x in (venue_n, last5_n, last3_n)):
        return None
    if any(x is None or x < 0 for x in (venue, last5, last3)):
        return None

    venue_s = _shrink(venue, venue_n, league_baseline)
    last5_s = _shrink(last5, last5_n, league_baseline)
    last3_s = _shrink(last3, last3_n, league_baseline)
    # Venue context leads, overall recent form provides stability, and the
    # shortest window is deliberately given the smallest weight.
    return 0.65 * venue_s + 0.25 * last5_s + 0.10 * last3_s


def _poisson_pmf(lam: float, maximum: int = 20) -> list[float]:
    if not math.isfinite(lam) or lam <= 0 or lam > 7.0:
        raise ValueError("Expected-goals intensity is outside the research model bounds")
    values = [math.exp(-lam)]
    for k in range(1, maximum + 1):
        values.append(values[-1] * lam / k)
    total = sum(values)
    if total <= 0 or not math.isfinite(total):
        raise ValueError("Poisson probability mass is invalid")
    return [x / total for x in values]


def scoreline_probabilities(lambda_home: float, lambda_away: float) -> dict[str, Any]:
    """Return a normalized scoreline matrix, total-goals pmf and market partitions."""
    home_p = _poisson_pmf(lambda_home)
    away_p = _poisson_pmf(lambda_away)
    matrix: list[tuple[int, int, float]] = []
    total_mass = 0.0
    for hg, ph in enumerate(home_p):
        for ag, pa in enumerate(away_p):
            probability = ph * pa
            matrix.append((hg, ag, probability))
            total_mass += probability
    if total_mass <= 0:
        raise ValueError("Scoreline matrix has no probability mass")
    matrix = [(hg, ag, p / total_mass) for hg, ag, p in matrix]

    totals: Counter[int] = Counter()
    home_win = draw = away_win = 0.0
    for hg, ag, probability in matrix:
        totals[hg + ag] += probability
        if hg > ag:
            home_win += probability
        elif hg == ag:
            draw += probability
        else:
            away_win += probability

    total_mode = max(sorted(totals), key=lambda goals: totals[goals])
    selected_total_probability = totals[total_mode]
    outcomes = {
        "HOME_WIN": home_win,
        "DRAW": draw,
        "AWAY_WIN": away_win,
    }
    selected_outcome = max(outcomes, key=outcomes.get)
    selected_outcome_probability = outcomes[selected_outcome]
    low_probability = sum(probability for goals, probability in totals.items() if goals <= LOW_GOALS_MAX)
    high_probability = sum(probability for goals, probability in totals.items() if goals > LOW_GOALS_MAX)
    selected_profile = "LOW" if low_probability >= high_probability else "HIGH"
    selected_profile_probability = max(low_probability, high_probability)

    if abs(sum(totals.values()) - 1.0) > 1e-10:
        raise ValueError("Total-goals probabilities do not sum to one")
    if abs(home_win + draw + away_win - 1.0) > 1e-10:
        raise ValueError("1X2 probabilities do not sum to one")
    if abs(low_probability + high_probability - 1.0) > 1e-10:
        raise ValueError("LOW/HIGH probabilities do not sum to one")

    return {
        "total_goals_mode": int(total_mode),
        "total_goals_mode_probability": selected_total_probability,
        "outcome": selected_outcome,
        "outcome_probability": selected_outcome_probability,
        "scoring_profile": selected_profile,
        "scoring_profile_probability": selected_profile_probability,
        "lambda_home": lambda_home,
        "lambda_away": lambda_away,
        "outcome_probabilities": outcomes,
        "low_probability": low_probability,
        "high_probability": high_probability,
        "probability_mass": sum(totals.values()),
        "scoreline_count": len(matrix),
    }


def forecast_fixture(
    spine_row: Mapping[str, Any],
    intelligence: Mapping[str, Any],
    team_state: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Create six experimental outputs for one fixture, or six explicit unavailable states."""
    fixture_id = str(spine_row.get("fixture_id") or "").strip()
    def unavailable(reason: str) -> tuple[dict[str, Any], dict[str, Any]]:
        values = {heading: f"UNAVAILABLE: {reason}" for heading in HEADINGS}
        return values, {
            "fixture_id": fixture_id,
            "status": "UNAVAILABLE",
            "reason": reason,
            "model_version": MODEL_VERSION,
            "model_status": MODEL_STATUS,
        }

    if not fixture_id or fixture_id != str(intelligence.get("fixture_id") or "").strip() or fixture_id != str(team_state.get("fixture_id") or "").strip():
        return unavailable("EXACT_FIXTURE_ID_MISMATCH")
    for side, spine_key, intel_key, state_key in (
        ("home", "provider_home_id", "provider_home_id", "provider_home_id"),
        ("away", "provider_away_id", "provider_away_id", "provider_away_id"),
    ):
        expected = str(spine_row.get(spine_key) or "").strip()
        if not expected or expected != str(intelligence.get(intel_key) or "").strip() or expected != str(team_state.get(state_key) or "").strip():
            return unavailable(f"EXACT_{side.upper()}_TEAM_ID_MISMATCH")

    kickoff = _timestamp(spine_row.get("kickoff_utc"))
    if kickoff is None:
        return unavailable("KICKOFF_TIMESTAMP_MISSING_OR_TIMEZONE_NAIVE")
    chronology_fields = (
        (intelligence, "footystats_snapshot_utc"),
        (intelligence, "footystats_max_time_utc"),
        (intelligence, "footystats_matches_retrieved_utc"),
        (team_state, "state_pit_cutoff_utc"),
        (team_state, "state_max_time_utc"),
        (team_state, "history_retrieved_utc"),
        (team_state, "home_last5_cutoff_utc"),
        (team_state, "away_last5_cutoff_utc"),
        (team_state, "home_venue_cutoff_utc"),
        (team_state, "away_venue_cutoff_utc"),
    )
    for source, field in chronology_fields:
        if not _pre_kickoff(source, field, kickoff):
            return unavailable(f"PRE_KICKOFF_PROVENANCE_FAILED:{field}")

    for field in ("home_history_status", "away_history_status"):
        if str(team_state.get(field) or "").upper() != "VERIFIED":
            return unavailable(f"TEAM_HISTORY_NOT_VERIFIED:{field}")

    # League baselines are same-generation, exact-league values. Latest-season
    # averages are anchored to the strict two-year league baseline.
    latest_n = _number(intelligence, "latest_season_league_sample_n")
    long_n = _number(intelligence, "league_2y_sample_n")
    latest_home = _number(intelligence, "latest_season_league_home_avg")
    latest_away = _number(intelligence, "latest_season_league_away_avg")
    long_home = _number(intelligence, "league_2y_home_avg")
    long_away = _number(intelligence, "league_2y_away_avg")
    if any(x is None for x in (latest_n, long_n, latest_home, latest_away, long_home, long_away)):
        return unavailable("LEAGUE_GOAL_BASELINE_MISSING")
    if latest_n < 20 or long_n < 30 or min(latest_home, latest_away, long_home, long_away) <= 0:
        return unavailable("LEAGUE_GOAL_BASELINE_SAMPLE_OR_RATE_INSUFFICIENT")

    base_home = _blend_league_baseline(latest_home, latest_n, long_home, long_n)
    base_away = _blend_league_baseline(latest_away, latest_n, long_away, long_n)

    home_attack = _team_rate(team_state, side="home", metric="gf", league_baseline=base_home)
    home_defence = _team_rate(team_state, side="home", metric="ga", league_baseline=base_away)
    away_attack = _team_rate(team_state, side="away", metric="gf", league_baseline=base_away)
    away_defence = _team_rate(team_state, side="away", metric="ga", league_baseline=base_home)
    if any(x is None for x in (home_attack, home_defence, away_attack, away_defence)):
        return unavailable("RECENT_FORM_OR_VENUE_RATE_SAMPLE_INSUFFICIENT")

    def safe_ratio(rate: float, baseline: float) -> float:
        return max(0.35, min(2.50, rate / baseline))

    home_attack_ratio = safe_ratio(home_attack, base_home)
    away_defence_ratio = safe_ratio(away_defence, base_home)
    away_attack_ratio = safe_ratio(away_attack, base_away)
    home_defence_ratio = safe_ratio(home_defence, base_away)

    lambda_home = base_home * math.sqrt(home_attack_ratio * away_defence_ratio)
    lambda_away = base_away * math.sqrt(away_attack_ratio * home_defence_ratio)

    # H2H receives a deliberately tiny, sample-gated adjustment; it is excluded
    # when fewer than four exact same-league meetings are verified before kickoff.
    h2h_n = _number(intelligence, "h2h_sample_n")
    h2h_avg = _number(intelligence, "h2h_avg_goals")
    h2h_last = _timestamp(intelligence.get("h2h_last_meeting_utc"))
    h2h_status = str(intelligence.get("h2h_status") or "").upper()
    h2h_used = False
    if h2h_n is not None and h2h_avg is not None and h2h_n >= 4 and h2h_avg >= 0 and h2h_last is not None and h2h_last < kickoff and h2h_status.startswith("VERIFIED"):
        league_total = base_home + base_away
        shrink = h2h_n / (h2h_n + H2H_PRIOR_STRENGTH)
        ratio = max(0.50, min(1.80, (h2h_avg + 0.10) / (league_total + 0.10)))
        multiplier = math.exp(0.05 * shrink * math.log(ratio))
        lambda_home *= multiplier
        lambda_away *= multiplier
        h2h_used = True

    lambda_home = max(0.05, min(6.5, lambda_home))
    lambda_away = max(0.05, min(6.5, lambda_away))
    result = scoreline_probabilities(lambda_home, lambda_away)

    values = {
        "Research Predicted Total Goals": result["total_goals_mode"],
        "Research Total Goals Probability %": round(100.0 * result["total_goals_mode_probability"], 2),
        "Research Predicted Match Outcome": result["outcome"],
        "Research Match Outcome Probability %": round(100.0 * result["outcome_probability"], 2),
        "Research Scoring Profile": result["scoring_profile"],
        "Research Scoring Profile Probability %": round(100.0 * result["scoring_profile_probability"], 2),
    }
    evidence = {
        "fixture_id": fixture_id,
        "status": "FORECASTED_RESEARCH_ONLY",
        "reason": "",
        "model_version": MODEL_VERSION,
        "model_status": MODEL_STATUS,
        "lambda_home": round(lambda_home, 6),
        "lambda_away": round(lambda_away, 6),
        "league_home_baseline": round(base_home, 6),
        "league_away_baseline": round(base_away, 6),
        "home_attack_rate_shrunk": round(home_attack, 6),
        "home_defence_rate_shrunk": round(home_defence, 6),
        "away_attack_rate_shrunk": round(away_attack, 6),
        "away_defence_rate_shrunk": round(away_defence, 6),
        "h2h_adjustment_used": h2h_used,
        "probability_mass": round(result["probability_mass"], 12),
        "scoreline_count": result["scoreline_count"],
        "outcome_probabilities": {key: round(100.0 * value, 4) for key, value in result["outcome_probabilities"].items()},
        "low_probability": round(100.0 * result["low_probability"], 4),
        "high_probability": round(100.0 * result["high_probability"], 4),
        "training_cutoff_utc": "NOT_FITTED: FIXED_SHRINKAGE_FORMULA",
        "calibration_status": "UNCALIBRATED_NO_ADEQUATE_OUT_OF_SAMPLE_VALIDATION",
        "production_certified": False,
        "betting_eligible": False,
    }
    return values, evidence


def build_forecast_set(
    spine: list[Mapping[str, Any]],
    intelligence_by_id: Mapping[str, Mapping[str, Any]],
    team_state_by_id: Mapping[str, Mapping[str, Any]],
    *,
    report_period_id: str,
    spine_sha256: str,
    fixture_id_set_sha256: str,
) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    forecasts: dict[str, dict[str, Any]] = {}
    evidence_rows: list[dict[str, Any]] = []
    for row in spine:
        fid = str(row.get("fixture_id") or "").strip()
        values, evidence = forecast_fixture(
            row,
            intelligence_by_id.get(fid, {}),
            team_state_by_id.get(fid, {}),
        )
        forecasts[fid] = values
        evidence_rows.append(evidence)
    status_counts = Counter(row["status"] for row in evidence_rows)
    reasons = Counter(row["reason"] for row in evidence_rows if row["reason"])
    summary = {
        "model_version": MODEL_VERSION,
        "model_status": MODEL_STATUS,
        "report_period_id": report_period_id,
        "fixture_rows": len(spine),
        "forecast_rows": status_counts.get("FORECASTED_RESEARCH_ONLY", 0),
        "unavailable_rows": status_counts.get("UNAVAILABLE", 0),
        "unavailable_reasons": dict(sorted(reasons.items())),
        "rolling_spine_sha256": spine_sha256,
        "fixture_id_set_sha256": fixture_id_set_sha256,
        "probability_method": "INDEPENDENT_POISSON_SCORELINE_MATRIX_WITH_SAMPLE_SHRINKAGE",
        "feature_weights": {
            "venue_rate": 0.65,
            "last5_rate": 0.25,
            "last3_rate": 0.10,
            "prior_strength_matches": PRIOR_STRENGTH,
            "h2h_max_total_intensity_adjustment": 0.05,
            "h2h_minimum_sample": 4,
        },
        "scoring_profile_definition": "LOW=0-2 total goals; HIGH=3+ total goals (O/U 2.5)",
        "calibration_status": "UNCALIBRATED_NO_ADEQUATE_OUT_OF_SAMPLE_VALIDATION",
        "historical_formula_lab_note": "Prior goal formula experiment had only 30 verified target actuals; not sufficient to claim forecast accuracy or calibration.",
        "production_certified": False,
        "betting_eligible": False,
        "oracle_v1_6_changed": False,
        "canonical_a_et_changed": False,
        "fixture_evidence": evidence_rows,
    }
    return forecasts, summary
