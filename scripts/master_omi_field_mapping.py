"""Canonical Master OMI current-row field mapping and identity guards."""
from __future__ import annotations

from datetime import datetime, timezone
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



def _parse_utc(value: Any) -> datetime | None:
    try:
        parsed=datetime.fromisoformat(_text(value).replace("Z","+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return None
        return parsed.astimezone(timezone.utc)
    except (TypeError,ValueError):
        return None


def _sample_ids(value: Any) -> list[str]:
    return [part.strip() for part in _text(value).split("|") if part.strip()]


def footystats_match_potential_fields(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> dict[str, Any]:
    """Expose only exact-match FootyStats pre-kickoff potential fields.

    The provider's Match Details endpoint describes these as pre-match stats
    averaged between the two teams. They remain provider indicators, not Oracle
    probabilities. Every value is admitted only with exact match/team/season
    identity and a captured timestamp strictly before kickoff.
    """
    output={}
    fixture_id=_text(fixture.get("fixture_id"))
    kickoff=_parse_utc(fixture.get("kickoff_utc"))
    retrieved=_parse_utc(intelligence.get("fs_match_potential_retrieved_utc"))
    # The original provider capture may belong to an earlier, larger cohort.
    # The current cohort is independently revalidated by the builder; those
    # revalidation hashes must match this exact current fixture generation.
    revalidation_status=_text(intelligence.get("fs_match_potential_revalidation_status"))
    revalidation_period=(
        _text(intelligence.get("fs_match_potential_revalidation_report_period_id"))
        or _text(intelligence.get("fs_match_potential_report_period_id"))
    )
    revalidation_spine=(
        _text(intelligence.get("fs_match_potential_revalidation_spine_sha256"))
        or _text(intelligence.get("fs_match_potential_spine_sha256"))
    )
    revalidation_fixture_set=(
        _text(intelligence.get("fs_match_potential_revalidation_fixture_id_set_sha256"))
        or _text(intelligence.get("fs_match_potential_fixture_id_set_sha256"))
    )
    exact_identity=(
        fixture_id
        and _text(intelligence.get("fs_match_potential_match_id"))==fixture_id
        and _text(intelligence.get("fs_match_potential_home_id"))==_text(fixture.get("provider_home_id"))
        and _text(intelligence.get("fs_match_potential_away_id"))==_text(fixture.get("provider_away_id"))
        and _text(intelligence.get("fs_match_potential_season_id"))==_text(fixture.get("league_season_id"))
        and revalidation_period==_text(fixture.get("report_period_id"))
    )
    captured_pre_kickoff=bool(kickoff and retrieved and retrieved<kickoff)
    captured_kickoff=_parse_utc(intelligence.get("fs_match_potential_kickoff_utc"))
    fixture_kickoff_matches=bool(kickoff and captured_kickoff and captured_kickoff==kickoff)
    provider_match_status=_text(intelligence.get("fs_match_potential_provider_match_status")).lower()
    try:
        no_home_away=int(float(intelligence.get("fs_match_potential_provider_no_home_away")))
    except (TypeError,ValueError):
        no_home_away=1
    generation_matches=(
        revalidation_spine==_text(fixture.get("rolling_spine_sha256"))
        and revalidation_fixture_set==_text(fixture.get("fixture_id_set_sha256"))
        and revalidation_period==_text(fixture.get("report_period_id"))
        and revalidation_status not in {"BLOCKED_SOURCE_GENERATION","BLOCKED_CURRENT_FIXTURE_IDENTITY_MISMATCH"}
    )
    provider_prematch=(
        _text(intelligence.get("fs_match_potential_status"))=="VERIFIED_PRE_KICKOFF"
        and provider_match_status=="incomplete"
        and no_home_away==0
        and fixture_kickoff_matches
    )
    valid_lineage=bool(exact_identity and captured_pre_kickoff and provider_prematch and generation_matches)
    mapping={
        "FootyStats BTTS Potential %":("fs_btts_potential","btts_potential"),
        "FootyStats Over 1.5 Potential %":("fs_o15_potential","o15_potential"),
        "FootyStats Over 2.5 Potential %":("fs_o25_potential","o25_potential"),
        "FootyStats Under 4.5 Potential %":("fs_u45_potential","u45_potential"),
    }
    for heading,(source_key,provider_key) in mapping.items():
        raw=intelligence.get(source_key)
        status=_text(intelligence.get(source_key+"_status"))
        source_key_value=_text(intelligence.get(source_key+"_source_key"))
        number=_number(raw)
        if not valid_lineage:
            if revalidation_status=="BLOCKED_SOURCE_GENERATION":
                reason="UNAVAILABLE: MATCH_POTENTIAL_SOURCE_GENERATION_NOT_TRUSTED"
            elif revalidation_status=="BLOCKED_CURRENT_FIXTURE_IDENTITY_MISMATCH":
                reason="UNAVAILABLE: CURRENT_FIXTURE_IDENTITY_DIFFERS_FROM_CACHED_MATCH"
            elif not fixture_kickoff_matches:
                reason="UNAVAILABLE: FIXTURE_KICKOFF_CHANGED_AFTER_FOOTYSTATS_CAPTURE"
            elif not exact_identity or not generation_matches:
                reason="UNAVAILABLE: EXACT_MATCH_OR_CURRENT_GENERATION_REVALIDATION_NOT_VERIFIED"
            elif not captured_pre_kickoff:
                reason="UNAVAILABLE: MATCH_POTENTIAL_NOT_CAPTURED_PRE_KICKOFF"
            else:
                # Preserve the provider's recorded failure reason. Do not relabel a
                # request failure as a fixture identity/home-away validation failure.
                source_failure = _text(raw)
                if source_failure.upper().startswith("UNAVAILABLE:"):
                    reason=source_failure
                elif no_home_away == 1:
                    reason="UNAVAILABLE: PROVIDER_FIXTURE_HAS_NO_HOME_AWAY_PARTICIPANTS"
                elif _text(intelligence.get("fs_match_potential_status")).upper()=="UNAVAILABLE":
                    reason="UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED_OR_PROVIDER_STATUS_UNAVAILABLE"
                else:
                    reason="UNAVAILABLE: PROVIDER_MATCH_NOT_VERIFIED_AS_UPCOMING_HOME_AWAY_FIXTURE"
            output[heading]=reason
        elif status=="DIRECT_PROVIDER" and source_key_value==provider_key and number is not None and 0<=number<=100:
            output[heading]=round(number,4)
        else:
            source_failure = _text(raw)
            output[heading]=(
                source_failure if source_failure.upper().startswith("UNAVAILABLE:")
                else "UNAVAILABLE: FOOTYSTATS_FIELD_NOT_SUPPLIED_OR_INVALID"
            )
    return output


TEAM_STRENGTH_VERSION="TFSI_V1.0"
TEAM_STRENGTH_NOTE=(
    "TFSI_V1.0 EXPERIMENTAL / NOT BACKTESTED: Last-5 PPG 30%; Last-3 PPG "
    "20% (momentum overlay on Last-5); Last-5 goal-balance 20%; side-specific "
    "venue PPG 20%; same-league H2H points share 10% when N>=3 (two-year H2H "
    "source window). Overlapping inputs are intentional and are not independent. "
    "Weights are renormalised over verified pre-kickoff evidence. TEAM_SCORE_CONFIDENCE "
    "is nominal evidence-weight coverage, not probability confidence. Descriptive "
    "0-100 form index only; not a match-win probability or Oracle V1.6 output."
)


def _valid_recent_component(
    *,
    side: str,
    window: str,
    team_state: Mapping[str, Any],
    kickoff: datetime,
    required_sample: int,
) -> tuple[float | None, float]:
    """Return PPG score (0-100) and sample reliability for exact pre-match history."""
    prefix=f"{side}_"
    n_value=_number(team_state.get(prefix+f"{window}_n"))
    ppg=_number(team_state.get(prefix+f"{window}_ppg"))
    n=int(n_value) if n_value is not None and n_value.is_integer() else 0
    ids=_sample_ids(team_state.get(prefix+f"{window}_source_fixture_ids"))
    cutoff_value=(
        team_state.get(prefix+"last5_cutoff_utc")
        if window in {"last3","last5"}
        else team_state.get(prefix+"venue_cutoff_utc")
    )
    cutoff=_parse_utc(cutoff_value)
    state_cutoffs=[
        _parse_utc(team_state.get("state_pit_cutoff_utc")),
        _parse_utc(team_state.get("state_max_time_utc")),
        _parse_utc(team_state.get("history_retrieved_utc")),
    ]
    if (
        n<required_sample
        or len(ids)!=n
        or len(set(ids))!=n
        or ppg is None
        or not 0<=ppg<=3
        or cutoff is None
        or cutoff>=kickoff
        or any(value is None or value>=kickoff for value in state_cutoffs)
    ):
        return None,0.0
    return (ppg/3.0)*100.0,min(n/required_sample,1.0)


def _valid_goal_balance_component(
    side: str,
    team_state: Mapping[str, Any],
    kickoff: datetime,
) -> tuple[float | None,float]:
    prefix=f"{side}_"
    n_value=_number(team_state.get(prefix+"last5_n"))
    n=int(n_value) if n_value is not None and n_value.is_integer() else 0
    gf=_number(team_state.get(prefix+"last5_gf_m"))
    ga=_number(team_state.get(prefix+"last5_ga_m"))
    ids=_sample_ids(team_state.get(prefix+"last5_source_fixture_ids"))
    cutoff=_parse_utc(team_state.get(prefix+"last5_cutoff_utc"))
    if (
        n<5 or len(ids)!=n or len(set(ids))!=n
        or gf is None or ga is None or gf<0 or ga<0
        or cutoff is None or cutoff>=kickoff
    ):
        return None,0.0
    differential=max(-2.0,min(2.0,gf-ga))
    return max(0.0,min(100.0,50.0+25.0*differential)),min(n/5.0,1.0)


def _valid_venue_component(
    side: str,
    team_state: Mapping[str, Any],
    kickoff: datetime,
) -> tuple[float | None,float]:
    prefix=f"{side}_"
    n_value=_number(team_state.get(prefix+"venue_sample"))
    ppg=_number(team_state.get(prefix+"venue_ppg"))
    n=int(n_value) if n_value is not None and n_value.is_integer() else 0
    ids=_sample_ids(team_state.get(prefix+"venue_source_fixture_ids"))
    cutoff=_parse_utc(team_state.get(prefix+"venue_cutoff_utc"))
    if (
        n<3 or len(ids)!=n or len(set(ids))!=n
        or ppg is None or not 0<=ppg<=3
        or cutoff is None or cutoff>=kickoff
    ):
        return None,0.0
    return (ppg/3.0)*100.0,min(n/5.0,1.0)


def _valid_h2h_component(
    side: str,
    intelligence: Mapping[str, Any],
    kickoff: datetime,
) -> tuple[float | None,float]:
    try:
        n=int(float(intelligence.get("h2h_sample_n") or 0))
        home_wins=int(float(intelligence.get("h2h_home_wins") or 0))
        draws=int(float(intelligence.get("h2h_draws") or 0))
        away_wins=int(float(intelligence.get("h2h_away_wins") or 0))
    except (TypeError,ValueError):
        return None,0.0
    ids=_sample_ids(intelligence.get("h2h_source_fixture_ids"))
    last_meeting=_parse_utc(intelligence.get("h2h_last_meeting_utc"))
    retrieved=_parse_utc(intelligence.get("footystats_matches_retrieved_utc"))
    if (
        n<3 or len(ids)!=n or len(set(ids))!=n
        or min(home_wins,draws,away_wins)<0
        or home_wins+draws+away_wins!=n
        or _text(intelligence.get("h2h_status"))!="VERIFIED_PRE_KICKOFF"
        or last_meeting is None or last_meeting>=kickoff
        or retrieved is None or retrieved>=kickoff
    ):
        return None,0.0
    wins=home_wins if side=="home" else away_wins
    return ((wins+0.5*draws)/n)*100.0,min(n/5.0,1.0)


def team_strength_fields(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
    team_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Calculate a transparent 0-100 recent-performance index for both teams.

    Inputs are the exact fixture's verified Last-3, Last-5, venue and same-league
    H2H evidence, all strictly pre-kickoff. Missing components are excluded and
    their weights renormalised; evidence coverage is reported separately.
    """
    kickoff=_parse_utc(fixture.get("kickoff_utc"))
    base={
        "TEAM_STRENGTH_VERSION":TEAM_STRENGTH_VERSION,
        "TEAM_SCORE_WINDOW_DAYS":730,
        "TEAM_SCORE_BACKTEST_NOTE":TEAM_STRENGTH_NOTE,
        "HOME_ATTACK_SCORE":"UNAVAILABLE: NOT_SEPARATELY_SCORED_IN_COMPOSITE_V1",
        "AWAY_ATTACK_SCORE":"UNAVAILABLE: NOT_SEPARATELY_SCORED_IN_COMPOSITE_V1",
        "HOME_DEFENCE_SCORE":"UNAVAILABLE: NOT_SEPARATELY_SCORED_IN_COMPOSITE_V1",
        "AWAY_DEFENCE_SCORE":"UNAVAILABLE: NOT_SEPARATELY_SCORED_IN_COMPOSITE_V1",
    }
    if kickoff is None:
        return {
            **base,
            "HOME_TEAM_SCORE":"UNAVAILABLE: FIXTURE_KICKOFF_NOT_VERIFIED",
            "AWAY_TEAM_SCORE":"UNAVAILABLE: FIXTURE_KICKOFF_NOT_VERIFIED",
            "TEAM_SCORE_DIFFERENCE":"UNAVAILABLE: FIXTURE_KICKOFF_NOT_VERIFIED",
            "TEAM_SCORE_STATUS":"UNAVAILABLE: FIXTURE_KICKOFF_NOT_VERIFIED",
            "TEAM_SCORE_AS_OF":"UNAVAILABLE",
            "TEAM_SCORE_CONFIDENCE":"UNAVAILABLE",
        }

    weights={
        "last5_ppg":30.0,
        "last3_ppg":20.0,
        "goal_balance":20.0,
        "venue_ppg":20.0,
        "h2h_points_share":10.0,
    }
    scores={}
    coverage={}
    for side in ("home","away"):
        l5,l5_cov=_valid_recent_component(
            side=side,window="last5",team_state=team_state,kickoff=kickoff,required_sample=5
        )
        l3,l3_cov=_valid_recent_component(
            side=side,window="last3",team_state=team_state,kickoff=kickoff,required_sample=3
        )
        goal,goal_cov=_valid_goal_balance_component(side,team_state,kickoff)
        venue,venue_cov=_valid_venue_component(side,team_state,kickoff)
        h2h,h2h_cov=_valid_h2h_component(side,intelligence,kickoff)
        components={
            "last5_ppg":(l5,l5_cov),
            "last3_ppg":(l3,l3_cov),
            "goal_balance":(goal,goal_cov),
            "venue_ppg":(venue,venue_cov),
            "h2h_points_share":(h2h,h2h_cov),
        }
        numerator=0.0
        denominator=0.0
        for name,(component,coverage_factor) in components.items():
            if component is None or coverage_factor<=0:
                continue
            effective=weights[name]*coverage_factor
            numerator+=component*effective
            denominator+=effective
        scores[side]=round(numerator/denominator,1) if denominator>0 and l5 is not None and l3 is not None else None
        coverage[side]=round(denominator,1)

    source_times=[
        _parse_utc(team_state.get("history_retrieved_utc")),
        _parse_utc(intelligence.get("footystats_matches_retrieved_utc")),
    ]
    valid_times=[value for value in source_times if value is not None and value<kickoff]
    as_of=max(valid_times).isoformat() if len(valid_times)==2 else "UNAVAILABLE: SOURCE_RETRIEVAL_CUTOFF_NOT_VERIFIED"

    if scores["home"] is None or scores["away"] is None:
        status="INSUFFICIENT_VERIFIED_RECENT_FORM"
        difference="UNAVAILABLE: BOTH_TEAM_SCORES_REQUIRED"
    else:
        status=(
            "CALCULATED_FULL_EVIDENCE"
            if coverage["home"]>=99.9 and coverage["away"]>=99.9
            else "CALCULATED_PARTIAL_EVIDENCE"
        )
        difference=round(scores["home"]-scores["away"],1)
    conf=min(coverage["home"],coverage["away"])
    return {
        **base,
        "HOME_TEAM_SCORE":scores["home"] if scores["home"] is not None else "UNAVAILABLE: INSUFFICIENT_VERIFIED_RECENT_FORM",
        "AWAY_TEAM_SCORE":scores["away"] if scores["away"] is not None else "UNAVAILABLE: INSUFFICIENT_VERIFIED_RECENT_FORM",
        "TEAM_SCORE_DIFFERENCE":difference,
        "TEAM_SCORE_STATUS":status,
        "TEAM_SCORE_AS_OF":as_of,
        "TEAM_SCORE_CONFIDENCE":conf if scores["home"] is not None and scores["away"] is not None else "UNAVAILABLE",
    }

def _historical_goal_consensus_evidence(intelligence: Mapping[str, Any]) -> dict[str, Any]:
    """Build a transparent median/spread across distinct, verified goal baselines.

    Baseline windows can overlap. This is a robust summary of distinct baseline
    definitions, not a pooling of independent samples and not a forecast.
    """
    source_expected = "FootyStats league-matches exact provider league/team/match IDs"
    fixture_id = _text(intelligence.get("fixture_id"))
    home_id = _text(intelligence.get("provider_home_id"))
    away_id = _text(intelligence.get("provider_away_id"))
    season_id = _text(intelligence.get("league_season_id"))
    home_name = _text(intelligence.get("home_team"))
    away_name = _text(intelligence.get("away_team"))
    source = _text(intelligence.get("goal_context_history_source"))
    kickoff = _parse_utc(intelligence.get("kickoff_utc"))
    window_start = _parse_utc(intelligence.get("goal_context_window_start_utc"))
    window_end = _parse_utc(intelligence.get("goal_context_window_end_utc"))
    max_time = _parse_utc(intelligence.get("footystats_max_time_utc"))
    retrieved = _parse_utc(intelligence.get("footystats_matches_retrieved_utc"))

    metadata_ok = bool(
        fixture_id and home_id and away_id and home_id != away_id
        and season_id and home_name and away_name
        and source == source_expected
        and kickoff is not None
        and window_start is not None and window_end is not None
        and window_start < window_end and window_end <= kickoff
        and max_time is not None and max_time < kickoff
        and retrieved is not None and retrieved < kickoff
    )
    baselines = []
    baseline_specs = (
        ("TWO_YEAR", "league_2y_total_avg", "league_2y_sample_n", "league_2y_source_fixture_ids"),
        ("LATEST_SEASON", "latest_season_league_total_avg", "latest_season_league_sample_n", "latest_season_source_fixture_ids"),
        ("PRIOR_YEAR_SAME_MONTH", "prior_year_same_month_total_avg", "prior_year_same_month_sample_n", "prior_year_same_month_source_fixture_ids"),
    )
    baseline_failures = {}
    if metadata_ok:
        for name, value_key, n_key, ids_key in baseline_specs:
            value = _number(intelligence.get(value_key))
            sample = _number(intelligence.get(n_key))
            source_ids = _sample_ids(intelligence.get(ids_key))
            valid = bool(
                value is not None and value >= 0
                and sample is not None and sample > 0 and sample.is_integer()
                and len(source_ids) == int(sample)
                and len(set(source_ids)) == len(source_ids)
            )
            if valid:
                baselines.append({
                    "name": name,
                    "average": float(value),
                    "sample_n": int(sample),
                    "source_fixture_ids": source_ids,
                })
            else:
                baseline_failures[name] = "UNAVAILABLE: BASELINE_VALUE_SAMPLE_OR_SOURCE_IDS_INVALID"
    else:
        baseline_failures = {
            name: "UNAVAILABLE: HISTORICAL_SOURCE_IDENTITY_OR_POINT_IN_TIME_CUTOFF_INVALID"
            for name, *_ in baseline_specs
        }

    values = sorted(item["average"] for item in baselines)
    count = len(baselines)
    if count == 0:
        consensus = "UNAVAILABLE: NO_VALID_POINT_IN_TIME_GOAL_BASELINE"
        spread = "UNAVAILABLE: NEED_TWO_VALID_BASELINES"
        potential_range = "UNAVAILABLE: NEED_TWO_VALID_BASELINES"
        evidence_quality = "UNAVAILABLE: NO_VALID_POINT_IN_TIME_GOAL_BASELINE"
    else:
        if count % 2:
            median_value = values[count // 2]
        else:
            median_value = (values[count // 2 - 1] + values[count // 2]) / 2.0
        consensus = round(median_value, 4)
        if count >= 2:
            spread_value = values[-1] - values[0]
            spread = round(spread_value, 4)
            potential_range = (
                f"{values[0]:.2f}-{values[-1]:.2f} goals "
                f"(descriptive baseline envelope; {count}/3 baseline types)"
            )
        else:
            spread = "UNAVAILABLE: NEED_TWO_VALID_BASELINES_FOR_SPREAD"
            potential_range = "UNAVAILABLE: NEED_TWO_VALID_BASELINES_FOR_RANGE"

        samples = {item["name"]: item["sample_n"] for item in baselines}
        sample_detail = ";".join(
            f"{name}_N={samples.get(name, 'N/A')}"
            for name, *_ in baseline_specs
        )
        completeness = "COMPLETE" if count == 3 else "PARTIAL"
        ids_union = set()
        overlap = 0
        for item in baselines:
            current_ids = set(item["source_fixture_ids"])
            overlap += len(ids_union.intersection(current_ids))
            ids_union.update(current_ids)
        overlap_label = "YES" if overlap else "NO"
        evidence_quality = (
            f"{completeness}_{count}_OF_3_BASELINES; {sample_detail}; "
            f"EXACT_SOURCE_IDS=PASS; PRE_KICKOFF=PASS; "
            f"BASELINE_WINDOW_OVERLAP={overlap_label}({overlap}); "
            "DESCRIPTIVE_ONLY_NOT_STATISTICAL_CONFIDENCE"
        )

    valid_types = "|".join(item["name"] for item in baselines)
    return {
        "fixture_id": fixture_id,
        "kickoff_utc": _text(intelligence.get("kickoff_utc")),
        "source": source,
        "metadata_status": "VERIFIED_EXACT_ID_PRE_KICKOFF" if metadata_ok else (
            "BLOCKED_SOURCE_IDENTITY_OR_CHRONOLOGY"
        ),
        "window_start_utc": _text(intelligence.get("goal_context_window_start_utc")),
        "window_end_utc": _text(intelligence.get("goal_context_window_end_utc")),
        "max_time_utc": _text(intelligence.get("footystats_max_time_utc")),
        "retrieved_utc": _text(intelligence.get("footystats_matches_retrieved_utc")),
        "baselines": baselines,
        "baseline_failures": baseline_failures,
        "baseline_count": count,
        "baseline_types": valid_types,
        "consensus": consensus,
        "spread": spread,
        "potential_range": potential_range,
        "evidence_quality": evidence_quality,
    }


def footystats_goal_context_qa_row(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> dict[str, Any]:
    """Fixture-keyed audit record for the three historical goal baselines."""
    result = _historical_goal_consensus_evidence(intelligence)
    baseline_by_name = {item["name"]: item for item in result["baselines"]}
    def details(name: str, field: str) -> Any:
        return baseline_by_name.get(name, {}).get(field, result["baseline_failures"].get(name, "UNAVAILABLE"))
    def ids(name: str) -> str:
        item = baseline_by_name.get(name)
        return "|".join(item["source_fixture_ids"]) if item else result["baseline_failures"].get(name, "UNAVAILABLE")
    return {
        "Fixture ID": _text(fixture.get("fixture_id")),
        "Fixture": f"{_text(fixture.get('home_team'))} vs {_text(fixture.get('away_team'))}",
        "Kickoff UTC": result["kickoff_utc"],
        "Source / Identity / PIT Status": result["metadata_status"],
        "Historical Source": result["source"],
        "2Y Avg Goals": details("TWO_YEAR", "average"),
        "2Y Sample N": details("TWO_YEAR", "sample_n"),
        "2Y Source Fixture IDs": ids("TWO_YEAR"),
        "Latest Season Avg Goals": details("LATEST_SEASON", "average"),
        "Latest Season Sample N": details("LATEST_SEASON", "sample_n"),
        "Latest Season Source Fixture IDs": ids("LATEST_SEASON"),
        "Prior-Year Same-Month Avg Goals": details("PRIOR_YEAR_SAME_MONTH", "average"),
        "Prior-Year Same-Month Sample N": details("PRIOR_YEAR_SAME_MONTH", "sample_n"),
        "Prior-Year Same-Month Source Fixture IDs": ids("PRIOR_YEAR_SAME_MONTH"),
        "Admitted Baseline Count": result["baseline_count"],
        "Admitted Baseline Types": result["baseline_types"],
        "Historical Goal Consensus": result["consensus"],
        "Historical Consensus Spread": result["spread"],
        "Potential Total Goals Research Range": result["potential_range"],
        "Historical Goal Evidence Quality": result["evidence_quality"],
        "Window Start UTC": result["window_start_utc"],
        "Window End UTC": result["window_end_utc"],
        "Provider Max-Time UTC": result["max_time_utc"],
        "Actual Retrieval UTC": result["retrieved_utc"],
    }


def footystats_goal_context_fields(intelligence: Mapping[str, Any]) -> dict[str, Any]:
    """Map exact-ID empirical same-league baselines and descriptive consensus.

    Consensus/spread/range use the approved median/max-minus-min/descriptive
    envelope across admitted 2Y, latest-season and prior-year-same-month baselines.
    They are descriptive history summaries, not probabilities or forecasts.
    """
    def v(key: str) -> Any:
        value=intelligence.get(key)
        if value in (None,""):
            return UNAVAILABLE
        return _number(value) if isinstance(value,(int,float)) or _text(value).replace(".","",1).replace("-","",1).isdigit() else value

    n=int(_number(intelligence.get("league_2y_sample_n")) or 0)
    history_source=_text(intelligence.get("goal_context_history_source"))
    history_start=_text(intelligence.get("goal_context_window_start_utc"))
    history_end=_text(intelligence.get("goal_context_window_end_utc"))
    history_ok=bool(n>0 and history_source and history_start and history_end)

    # Keep GK:GU team-season empirical values out of this league-history mapper.
    # Those headings are owned by footystats_empirical_fields; mapping 2Y league
    # rates to the same labels silently overwrote the intended home/away means.
    mapping={
        "FootyStats League Avg Home Goals (2Y)":"league_2y_home_avg",
        "FootyStats League Avg Away Goals (2Y)":"league_2y_away_avg",
        "FootyStats League Avg Total Goals (2Y)":"league_2y_total_avg",
        "FootyStats League Sample N (2Y)":"league_2y_sample_n",
        # These legacy aliases have the same governed 2Y league-goal definitions
        # as the FootyStats-prefixed fields above. Keep both surfaces populated
        # from the exact same source keys so the current sheet does not diverge.
        "League Avg Home Goals (2Y Available)":"league_2y_home_avg",
        "League Avg Away Goals (2Y Available)":"league_2y_away_avg",
        "League Avg Total Goals (2Y Available)":"league_2y_total_avg",
        "League Sample N (2Y Available)":"league_2y_sample_n",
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

    # Apply the approved historical-goal research summary only after exact
    # fixture/team/season identity, source IDs, sample denominators and strict
    # pre-kickoff max-time/retrieval checks pass.
    consensus = _historical_goal_consensus_evidence(intelligence)
    output["FootyStats Historical Goal Consensus"] = consensus["consensus"]
    output["Historical Goal Consensus"] = consensus["consensus"]
    output["FootyStats Historical Consensus Spread"] = consensus["spread"]
    output["Historical Consensus Spread"] = consensus["spread"]
    output["FootyStats Potential Total Goals Research Range"] = consensus["potential_range"]
    output["Potential Total Goals Research Range"] = consensus["potential_range"]
    output["FootyStats Historical Goal Evidence Quality"] = consensus["evidence_quality"]
    output["Historical Goal Evidence Quality"] = consensus["evidence_quality"]

    # No consensus-strength scale or goal-signal threshold has been approved.
    # Keep these separate from the numeric empirical consensus and never treat
    # them as forecast probabilities or statistical confidence.
    output["FootyStats Historical Consensus Strength"] = "UNAVAILABLE: CONSENSUS_STRENGTH_SCALE_NOT_APPROVED"
    output["Historical Consensus Strength"] = "UNAVAILABLE: CONSENSUS_STRENGTH_SCALE_NOT_APPROVED"
    output["FootyStats Goal Signal"] = "UNAVAILABLE: GOAL_SIGNAL_THRESHOLD_NOT_APPROVED"
    output["FootyStats Signal Quality"] = "UNAVAILABLE: SIGNAL_QUALITY_RULE_NOT_APPROVED"
    output["FootyStats Evidence Label"] = (
        f"FOOTYSTATS_EXACT_LEAGUE_MATCH_IDS; DISTINCT_BASELINES={consensus['baseline_types'] or 'NONE'}; "
        "BASELINE_WINDOWS_MAY_OVERLAP; DESCRIPTIVE_ONLY"
        if consensus["metadata_status"] == "VERIFIED_EXACT_ID_PRE_KICKOFF"
        else "UNAVAILABLE: HISTORICAL_MATCH_SOURCE_IDENTITY_OR_CHRONOLOGY_NOT_VERIFIED"
    )

    # Context data completeness is descriptive; it never confers production or
    # betting eligibility and does not turn research-only metrics into signals.
    # Keep unavailable model signals separate from descriptive empirical
    # historical context. Evidence quality is a provenance/completeness label,
    # not a probability or confidence score.
    return output



def _verified_last5_ppg(side: str, team_state: Mapping[str, Any], kickoff: datetime) -> float | None:
    """Recompute Last-5 PPG from five exact-ID, strictly pre-kickoff results."""
    prefix = f"{side}_"
    form = team_state.get(prefix + "last5_form")
    points = _points_from_form(form)
    n_value = _number(team_state.get(prefix + "last5_n"))
    stored_ppg = _number(team_state.get(prefix + "last5_ppg"))
    ids = _sample_ids(team_state.get(prefix + "last5_source_fixture_ids"))
    cutoff = _parse_utc(team_state.get(prefix + "last5_cutoff_utc"))
    shared_cutoffs = [
        _parse_utc(team_state.get("state_pit_cutoff_utc")),
        _parse_utc(team_state.get("state_max_time_utc")),
        _parse_utc(team_state.get("history_retrieved_utc")),
    ]
    if (
        points is None or n_value is None or not n_value.is_integer()
        or int(n_value) != 5 or len(ids) != 5 or len(set(ids)) != 5
        or cutoff is None or cutoff >= kickoff
        or any(value is None or value >= kickoff for value in shared_cutoffs)
        or stored_ppg is None or not 0 <= stored_ppg <= 3
    ):
        return None
    recomputed = points / 5.0
    if abs(recomputed - stored_ppg) > 1e-6:
        return None
    return round(recomputed, 4)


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

    home_position_status = _text(intelligence.get("fs_home_table_position_status"))
    away_position_status = _text(intelligence.get("fs_away_table_position_status"))
    # League positions require their own provider identity, source key and
    # per-field retrieval/cutoff timestamps. Reject zero/sentinel ranks.
    home_position_number = _field_direct_value(intelligence, fixture, "home", "table_position")
    away_position_number = _field_direct_value(intelligence, fixture, "away", "table_position")
    home_position_valid = home_position_number is not None
    away_position_valid = away_position_number is not None
    home_pos = str(int(home_position_number)) if home_position_valid else (
        "UNAVAILABLE: PROVIDER_TABLE_POSITION_INVALID_OR_MISSING"
    )
    away_pos = str(int(away_position_number)) if away_position_valid else (
        "UNAVAILABLE: PROVIDER_TABLE_POSITION_INVALID_OR_MISSING"
    )
    if home_position_valid and away_position_valid:
        league_position = _pair(home_pos, away_pos)
        league_table_status = "VERIFIED_PRE_KICKOFF_PROVIDER_SNAPSHOT"
    elif home_position_status == "DIRECT_PROVIDER" and away_position_status == "DIRECT_PROVIDER":
        league_position = "UNAVAILABLE: PROVIDER_TABLE_POSITION_INVALID_OR_MISSING"
        league_table_status = "PARTIAL_OR_INVALID_PROVIDER_TABLE_POSITION"
    else:
        league_position = "UNAVAILABLE: PROVIDER_TABLE_POSITION_NOT_VERIFIED"
        league_table_status = "UNAVAILABLE_OR_UNVERIFIED_PROVIDER_TABLE_POSITION"

    home_gf = team_state.get("home_last5_gf_m")
    away_gf = team_state.get("away_last5_gf_m")
    home_ga = team_state.get("home_last5_ga_m")
    away_ga = team_state.get("away_last5_ga_m")
    home_ppg = team_state.get("home_last5_ppg")
    away_ppg = team_state.get("away_last5_ppg")

    # Recompute descriptive form PPG only from five exact-ID results and
    # independently enforced pre-kickoff cutoffs.
    kickoff = _parse_utc(fixture.get("kickoff_utc"))
    home_form_ppg = _verified_last5_ppg("home", team_state, kickoff) if kickoff else None
    away_form_ppg = _verified_last5_ppg("away", team_state, kickoff) if kickoff else None
    home_last5_ids = _sample_ids(team_state.get("home_last5_source_fixture_ids"))
    away_last5_ids = _sample_ids(team_state.get("away_last5_source_fixture_ids"))
    history_source_fixture_ids = (
        ";".join(home_last5_ids + away_last5_ids)
        if home_form_ppg is not None and away_form_ppg is not None
        and len(home_last5_ids) == 5 and len(set(home_last5_ids)) == 5
        and len(away_last5_ids) == 5 and len(set(away_last5_ids)) == 5
        else "UNAVAILABLE: BOTH_TEAMS_REQUIRE_FIVE_VERIFIED_LAST5_FIXTURE_IDS"
    )
    if home_form_ppg is not None and away_form_ppg is not None:
        form_ppg_difference = round(home_form_ppg - away_form_ppg, 4)
        if form_ppg_difference > 0:
            form_edge_signal = "HOME_FORM_PPG_ADVANTAGE"
        elif form_ppg_difference < 0:
            form_edge_signal = "AWAY_FORM_PPG_ADVANTAGE"
        else:
            form_edge_signal = "EQUAL_FORM_PPG"
    else:
        form_ppg_difference = UNAVAILABLE
        form_edge_signal = "UNAVAILABLE: LAST5_SOURCE_OR_CHRONOLOGY_NOT_VERIFIED"

    h2h_n = int(_number(intelligence.get("h2h_sample_n")) or 0)
    h2h_status = _text(intelligence.get("h2h_status"))
    h2h_summary = _text(intelligence.get("h2h_last5_summary"))
    h2h_has_data = h2h_n>0 and h2h_status=="VERIFIED_PRE_KICKOFF"
    h2h_compact = "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H"
    if h2h_has_data and h2h_summary:
        compact_rows = []
        for line in h2h_summary.splitlines():
            parts = line.strip().split()
            if len(parts) < 3 or len(parts[0]) != 10:
                continue
            score = next((
                token for token in parts[1:]
                if token.count("-") == 1
                and all(piece.isdigit() for piece in token.split("-"))
            ), None)
            if score:
                compact_rows.append((parts[0], score))
        compact_rows.sort(key=lambda item: item[0], reverse=True)
        if compact_rows:
            h2h_compact = "; ".join(
                f"{date}: {score}" for date, score in compact_rows[:5]
            )
        else:
            h2h_compact = "UNAVAILABLE: H2H SUMMARY FORMAT NOT RECOGNISED"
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


    if home_points is None or away_points is None:
        recent_points = "UNAVAILABLE: BOTH TEAMS NEED FIVE VERIFIED MATCHES"
    else:
        recent_points = f"{home_points} vs {away_points}"

    return {
        "BTTS Yes": verified_empirical_btts_rate(fixture, intelligence),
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
        "Home Form PPG": home_form_ppg if home_form_ppg is not None else "UNAVAILABLE: LAST5_PPG_NOT_VERIFIED",
        "Away Form PPG": away_form_ppg if away_form_ppg is not None else "UNAVAILABLE: LAST5_PPG_NOT_VERIFIED",
        "Form PPG Differential": form_ppg_difference,
        "Form Edge Signal": form_edge_signal,
        "History Source Fixture IDs": history_source_fixture_ids,
        "League Recent Avg Goals (Team-Form)": "UNAVAILABLE: COMPLETE_CURRENT_LEAGUE_TEAM_COHORT_NOT_AVAILABLE",
        "League Form Sample (Teams)": "UNAVAILABLE: COMPLETE_CURRENT_LEAGUE_TEAM_COHORT_NOT_AVAILABLE",
        "Home Form Rank (League)": "UNAVAILABLE: COMPLETE_LEAGUE_TEAM_COHORT_AND_TIEBREAK_REQUIRED",
        "Home Form Tier": "UNAVAILABLE: APPROVED_LEAGUE_FORM_TIER_THRESHOLDS_REQUIRED",
        "Away Form Rank (League)": "UNAVAILABLE: COMPLETE_LEAGUE_TEAM_COHORT_AND_TIEBREAK_REQUIRED",
        "Away Form Tier": "UNAVAILABLE: APPROVED_LEAGUE_FORM_TIER_THRESHOLDS_REQUIRED",
        # These three indices have a separate source-defined scale. Never invent or
        # substitute LTSS values where the original index source is not available.
        "Attacking Index": "UNAVAILABLE: SOURCE INDEX NOT PRESENT",
        "Defensive Index": "UNAVAILABLE: SOURCE INDEX NOT PRESENT",
        "TOTAL Index": "UNAVAILABLE: SOURCE INDEX NOT PRESENT",
        "H2H Last 5 Summary": h2h_summary,
        "H2H Last-5": h2h_compact,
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
        # The cutoff is the provider query's maximum historical time (kickoff - 1s),
        # not the time at which the API call must have occurred. A pre-match snapshot
        # is often retrieved before that future max-time boundary. Require both
        # timestamps to be timezone-aware and strictly before kickoff; do not require
        # retrieval_time >= max_time.
        or cutoff_dt>=kickoff_dt
        or retrieved_dt>=kickoff_dt
    ):
        return None

    # Enforce metric-native bounds before allowing a provider value into Excel.
    if metric.endswith("_pct") and not 0 <= value <= 100:
        return None
    if metric == "ppg" and not 0 <= value <= 3:
        return None
    if metric.startswith("matches_played") and (value < 0 or not value.is_integer()):
        return None
    if metric == "table_position" and (value <= 0 or not value.is_integer()):
        return None
    if any(token in metric for token in ("avg_goals", "gf_m", "ga_m", "xg_")) and value < 0:
        return None
    return value



def verified_empirical_btts_rate(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> float | str:
    """Pool the two teams' verified season BTTS rates using actual match counts.

    CURRENT D / BTTS Yes is an empirical historical rate, per its D1 comment.
    Pool each team's provider rate using that team's own season matches-played
    denominator; do not use an unweighted mean or an Oracle V1.6 forecast.
    Each team's rate and denominator must independently pass exact team-ID,
    source-key, range and pre-kickoff timestamp validation.
    """
    expected_keys = {
        "fs_home_btts_pct": "seasonBTTSPercentage_overall",
        "fs_away_btts_pct": "seasonBTTSPercentage_overall",
        "fs_home_matches_played": "seasonMatchesPlayed_overall",
        "fs_away_matches_played": "seasonMatchesPlayed_overall",
    }
    if any(
        _text(intelligence.get(field + "_source_key")) != source_key
        for field, source_key in expected_keys.items()
    ):
        return "UNAVAILABLE: EMPIRICAL_BTTS_SOURCE_KEY_NOT_VERIFIED"

    home_rate = _field_direct_value(intelligence, fixture, "home", "btts_pct")
    away_rate = _field_direct_value(intelligence, fixture, "away", "btts_pct")
    home_n = _field_direct_value(intelligence, fixture, "home", "matches_played")
    away_n = _field_direct_value(intelligence, fixture, "away", "matches_played")
    if (
        home_rate is None or away_rate is None
        or home_n is None or away_n is None
        or home_n <= 0 or away_n <= 0
        or not home_n.is_integer() or not away_n.is_integer()
    ):
        return "UNAVAILABLE: BOTH_TEAMS_REQUIRE_VERIFIED_BTTS_AND_MATCH_COUNTS"

    denominator = home_n + away_n
    if denominator <= 0:
        return "UNAVAILABLE: EMPIRICAL_BTTS_SAMPLE_SIZE_ZERO"
    numerator = (home_rate * home_n) + (away_rate * away_n)
    return round(numerator / denominator, 4)


def footystats_team_intelligence_fields(
    fixture: Mapping[str, Any],
    intelligence: Mapping[str, Any],
) -> dict[str, Any]:
    """Populate direct FootyStats team descriptive fields with field-level PIT checks.

    This intentionally excludes provider match probabilities and risk percentages:
    team-season win/draw/loss rates are not fixture win probabilities, and no
    approved fixture-risk measure is supplied by the current provider response.
    """
    mapping = {
        "FootyStats Home BTTS %": ("home", "btts_pct"),
        "FootyStats Away BTTS %": ("away", "btts_pct"),
        "FootyStats Home O1.5 Match %": ("home", "over15_pct"),
        "FootyStats Away O1.5 Match %": ("away", "over15_pct"),
        "FootyStats Home O2.5 Match %": ("home", "over25_pct"),
        "FootyStats Away O2.5 Match %": ("away", "over25_pct"),
        "FootyStats Home O3.5 Match %": ("home", "over35_pct"),
        "FootyStats Away O3.5 Match %": ("away", "over35_pct"),
        "FootyStats Home U4.5 Match %": ("home", "under45_pct"),
        "FootyStats Away U4.5 Match %": ("away", "under45_pct"),
        "FootyStats Home Team O1.5 %": ("home", "team_over15_pct"),
        "FootyStats Away Team O1.5 %": ("away", "team_over15_pct"),
        "FootyStats Home Clean Sheet %": ("home", "cs_pct"),
        "FootyStats Away Clean Sheet %": ("away", "cs_pct"),
        "FootyStats Home Failed To Score %": ("home", "fts_pct"),
        "FootyStats Away Failed To Score %": ("away", "fts_pct"),
    }
    output: dict[str, Any] = {}
    for heading, (side, metric) in mapping.items():
        field = f"fs_{side}_{metric}"
        value = _field_direct_value(intelligence, fixture, side, metric)
        if value is not None:
            output[heading] = value
            continue
        status = _text(intelligence.get(field + "_status")).upper()
        reason = _text(intelligence.get(field + "_missingness_reason"))
        if reason:
            output[heading] = "UNAVAILABLE: " + reason
        elif status == "DIRECT_PROVIDER":
            output[heading] = "UNAVAILABLE: DIRECT_PROVIDER_VALUE_FAILED_IDENTITY_TIME_OR_RANGE_VALIDATION"
        elif status:
            output[heading] = f"UNAVAILABLE: PROVIDER_STATUS_{status}"
        else:
            output[heading] = "UNAVAILABLE: PROVIDER_FIELD_NOT_SUPPLIED"
    return output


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
        "home_o05":_field_direct_value(intelligence,fixture,"home","over05_pct"),
        "away_o05":_field_direct_value(intelligence,fixture,"away","over05_pct"),
        "home_o15":_field_direct_value(intelligence,fixture,"home","over15_pct"),
        "away_o15":_field_direct_value(intelligence,fixture,"away","over15_pct"),
        "home_o25":_field_direct_value(intelligence,fixture,"home","over25_pct"),
        "away_o25":_field_direct_value(intelligence,fixture,"away","over25_pct"),
        "home_o35":_field_direct_value(intelligence,fixture,"home","over35_pct"),
        "away_o35":_field_direct_value(intelligence,fixture,"away","over35_pct"),
        "home_o45":_field_direct_value(intelligence,fixture,"home","over45_pct"),
        "away_o45":_field_direct_value(intelligence,fixture,"away","over45_pct"),
        "home_u35":_field_direct_value(intelligence,fixture,"home","under35_pct"),
        "away_u35":_field_direct_value(intelligence,fixture,"away","under35_pct"),
        "home_u45":_field_direct_value(intelligence,fixture,"home","under45_pct"),
        "away_u45":_field_direct_value(intelligence,fixture,"away","under45_pct"),
    }

    def mean_pair(left: str, right: str) -> float | str:
        a,b=metrics[left],metrics[right]
        return (a+b)/2 if a is not None and b is not None else "UNAVAILABLE: BOTH TEAM-SIDE VALUES REQUIRED"

    o05=mean_pair("home_o05","away_o05")
    o15=mean_pair("home_o15","away_o15")
    o25=mean_pair("home_o25","away_o25")
    o35=mean_pair("home_o35","away_o35")
    o45=mean_pair("home_o45","away_o45")
    u35=mean_pair("home_u35","away_u35")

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
        "FootyStats Pre-Match O0.5 %":o05,
        "FootyStats Pre-Match O3.5 %":o35,
        "FootyStats Pre-Match O4.5 %":o45,
        "FootyStats Pre-Match U3.5 %":u35,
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
    """Expose provider team-season xG averages after exact field-key and PIT checks.

    HA:HB use xG-for averages only. xG-against is an additional provenance
    quality check, not substituted into the xG-for fields. No fixture xG is
    calculated from team-season averages.
    """
    expected_keys = {
        ("home", "xg_for_avg"): "xg_for_avg_overall",
        ("away", "xg_for_avg"): "xg_for_avg_overall",
        ("home", "xg_against_avg"): "xg_against_avg_overall",
        ("away", "xg_against_avg"): "xg_against_avg_overall",
    }

    def direct(side: str, metric: str) -> float | None:
        field = f"fs_{side}_{metric}"
        if _text(intelligence.get(field + "_source_key")) != expected_keys[(side, metric)]:
            return None
        return _field_direct_value(intelligence, fixture, side, metric)

    home_for = direct("home", "xg_for_avg")
    away_for = direct("away", "xg_for_avg")
    home_against = direct("home", "xg_against_avg")
    away_against = direct("away", "xg_against_avg")
    all_direct = all(x is not None for x in (home_for, away_for, home_against, away_against))
    status = (
        "VERIFIED_PRE_KICKOFF_TEAM_SEASON_SNAPSHOT"
        if all_direct else "UNAVAILABLE_OR_UNVERIFIED_PROVIDER_XG"
    )
    return {
        "FootyStats Home xG For AVG (Provider)": (
            home_for if home_for is not None
            else "UNAVAILABLE: PROVIDER_HOME_XG_FOR_SOURCE_IDENTITY_KEY_OR_CUTOFF_FAILED"
        ),
        "FootyStats Away xG For AVG (Provider)": (
            away_for if away_for is not None
            else "UNAVAILABLE: PROVIDER_AWAY_XG_FOR_SOURCE_IDENTITY_KEY_OR_CUTOFF_FAILED"
        ),
        "FootyStats Total xG AVG (Provider)": "UNAVAILABLE: NO_VERIFIED_FIXTURE_LEVEL_COMBINED_XG_FIELD",
        "FootyStats Pre-Match Home xG Audit": "UNAVAILABLE: TEAM_SEASON_AVG_IS_NOT_FIXTURE_XG",
        "FootyStats Pre-Match Away xG Audit": "UNAVAILABLE: TEAM_SEASON_AVG_IS_NOT_FIXTURE_XG",
        "FootyStats Pre-Match Total xG Audit": "UNAVAILABLE: TEAM_SEASON_AVG_IS_NOT_FIXTURE_XG",
        "FootyStats xG Temporal Provenance Status": status,
        "FootyStats xG Prediction Use Status": "RESEARCH_ONLY_NOT_USED_IN_ORACLE_V1_6",
        "FootyStats xG Betting Eligibility": "NO",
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
