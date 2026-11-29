"""Point-in-time league and team goal environment from exact FootyStats match history."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable, Mapping


UNAVAILABLE = "UNAVAILABLE: NO VERIFIED MATCHES IN WINDOW"


def _utc(value: Any) -> datetime:
    if isinstance(value, datetime):
        d=value
    elif isinstance(value,(int,float)):
        d=datetime.fromtimestamp(float(value),tz=timezone.utc)
    else:
        d=datetime.fromisoformat(str(value).replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None:
        raise ValueError("Historical match timestamps must be timezone-aware")
    return d.astimezone(timezone.utc)


def _two_years_before(kickoff: datetime) -> datetime:
    try:
        return kickoff.replace(year=kickoff.year-2)
    except ValueError:
        return kickoff.replace(year=kickoff.year-2,month=2,day=28)


def _normalise_matches(records: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    by_id: dict[str,dict[str,Any]]={}
    for row in records:
        match_id=str(row.get("id") or row.get("match_id") or row.get("fixture_id") or "").strip()
        if not match_id:
            continue
        # Provider goal-context features must use completed results only.
        if str(row.get("status") or "").strip().lower() != "complete":
            continue
        timestamp_value=row.get("timestamp",row.get("date_unix"))
        if timestamp_value in (None,""):
            continue
        try:
            timestamp=_utc(timestamp_value)
            home_goals=float(row.get("home_goals",row.get("homeGoalCount")))
            away_goals=float(row.get("away_goals",row.get("awayGoalCount")))
        except (TypeError,ValueError,OverflowError):
            continue
        if (
            home_goals<0 or away_goals<0
            or not home_goals.is_integer() or not away_goals.is_integer()
        ):
            continue
        item={
            "fixture_id":match_id,
            "timestamp":timestamp,
            "home_team_id":str(row.get("home_team_id",row.get("homeID")) or "").strip(),
            "away_team_id":str(row.get("away_team_id",row.get("awayID")) or "").strip(),
            "home_goals":int(home_goals),
            "away_goals":int(away_goals),
            "source_season_id":str(row.get("source_season_id",row.get("oracle_source_season_id")) or "").strip()
        }
        previous=by_id.get(match_id)
        if previous and previous!=item:
            raise ValueError(f"Duplicate provider Match ID {match_id} has conflicting goal context")
        by_id[match_id]=item
    return sorted(by_id.values(),key=lambda x:(x["timestamp"],x["fixture_id"]))


def build_goal_context(
    current_season_matches: Iterable[Mapping[str, Any]],
    historical_matches: Iterable[Mapping[str, Any]],
    *,
    target_home_id: str,
    target_away_id: str,
    kickoff_utc: Any,
) -> dict[str, Any]:
    """Calculate only descriptive pre-fixture averages with traceable source IDs.

    Current season and historical matches must already be scoped to the exact provider
    competition/league. All fields use matches with timestamps strictly before kickoff.
    Historical baseline is the rolling calendar two-year period ending at kickoff.
    """
    kickoff=_utc(kickoff_utc)
    history_start=_two_years_before(kickoff)
    home_id=str(target_home_id).strip()
    away_id=str(target_away_id).strip()
    if not home_id or not away_id or home_id==away_id:
        raise ValueError("Target Team IDs must be exact and distinct")

    historic_all=_normalise_matches(historical_matches)
    two_year=[
        m for m in historic_all
        if history_start<=m["timestamp"]<kickoff
    ]
    prior_same_month=[
        m for m in two_year
        if m["timestamp"].year==kickoff.year-1 and m["timestamp"].month==kickoff.month
    ]
    current_all=_normalise_matches(current_season_matches)
    current=[
        m for m in current_all
        if m["timestamp"]<kickoff
    ]

    def league_rates(rows: list[dict[str,Any]]) -> dict[str,Any]:
        n=len(rows)
        if n==0:
            return {"home":UNAVAILABLE,"away":UNAVAILABLE,"total":UNAVAILABLE,"sample":0,"ids":""}
        home=sum(m["home_goals"] for m in rows)/n
        away=sum(m["away_goals"] for m in rows)/n
        return {
            "home":home,"away":away,"total":home+away,"sample":n,
            "ids":"|".join(m["fixture_id"] for m in rows)
        }

    def team_venue_rates(rows: list[dict[str,Any]], team_id: str, venue: str) -> dict[str,Any]:
        if venue=="home":
            selected=[m for m in rows if m["home_team_id"]==team_id]
            scored=[m["home_goals"] for m in selected]
            conceded=[m["away_goals"] for m in selected]
        elif venue=="away":
            selected=[m for m in rows if m["away_team_id"]==team_id]
            scored=[m["away_goals"] for m in selected]
            conceded=[m["home_goals"] for m in selected]
        else:
            raise ValueError("venue must be home or away")
        n=len(selected)
        return {
            "scoring":sum(scored)/n if n else UNAVAILABLE,
            "conceding":sum(conceded)/n if n else UNAVAILABLE,
            "sample":n,
            "ids":"|".join(m["fixture_id"] for m in selected)
        }

    two_year_rates=league_rates(two_year)
    prior_rates=league_rates(prior_same_month)

    two_year_n=len(two_year)
    two_year_totals=[m["home_goals"]+m["away_goals"] for m in two_year]
    two_year_rates_pct={
        "over05":100*sum(total>=1 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "over15":100*sum(total>=2 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "over25":100*sum(total>=3 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "over35":100*sum(total>=4 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "over45":100*sum(total>=5 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "under15":100*sum(total<=1 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "under25":100*sum(total<=2 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "under35":100*sum(total<=3 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "under45":100*sum(total<=4 for total in two_year_totals)/two_year_n if two_year_n else UNAVAILABLE,
        "btts":100*sum(m["home_goals"]>0 and m["away_goals"]>0 for m in two_year)/two_year_n if two_year_n else UNAVAILABLE
    }
    latest_rates=league_rates(current)
    home_history=team_venue_rates(two_year,home_id,"home")
    away_history=team_venue_rates(two_year,away_id,"away")
    home_latest=team_venue_rates(current,home_id,"home")
    away_latest=team_venue_rates(current,away_id,"away")

    def ratio_percent(current_value: Any, baseline_value: Any) -> float | str:
        try:
            current_num=float(current_value)
            base_num=float(baseline_value)
        except (TypeError,ValueError):
            return "UNAVAILABLE: BOTH BASELINES REQUIRED"
        if base_num==0:
            return "UNAVAILABLE: ZERO BASELINE"
        return (current_num/base_num-1.0)*100.0

    current_vs_2y=ratio_percent(latest_rates["total"],two_year_rates["total"])
    current_vs_prior=ratio_percent(latest_rates["total"],prior_rates["total"])
    if isinstance(current_vs_2y,(int,float)):
        direction="ABOVE_2Y_BASELINE" if current_vs_2y>0 else "BELOW_2Y_BASELINE" if current_vs_2y<0 else "ALIGNED_TO_2Y_BASELINE"
    else:
        direction="UNAVAILABLE: BASELINE NOT AVAILABLE"

    return {
        "league_2y_home_avg":two_year_rates["home"],
        "league_2y_away_avg":two_year_rates["away"],
        "league_2y_total_avg":two_year_rates["total"],
        "league_2y_sample_n":two_year_rates["sample"],
        "league_2y_source_fixture_ids":two_year_rates["ids"],
        "league_2y_over05_pct":two_year_rates_pct["over05"],
        "league_2y_over15_pct":two_year_rates_pct["over15"],
        "league_2y_over25_pct":two_year_rates_pct["over25"],
        "league_2y_over35_pct":two_year_rates_pct["over35"],
        "league_2y_over45_pct":two_year_rates_pct["over45"],
        "league_2y_under15_pct":two_year_rates_pct["under15"],
        "league_2y_under25_pct":two_year_rates_pct["under25"],
        "league_2y_under35_pct":two_year_rates_pct["under35"],
        "league_2y_under45_pct":two_year_rates_pct["under45"],
        "league_2y_btts_pct":two_year_rates_pct["btts"],
        "prior_year_same_month_home_avg":prior_rates["home"],
        "prior_year_same_month_away_avg":prior_rates["away"],
        "prior_year_same_month_total_avg":prior_rates["total"],
        "prior_year_same_month_sample_n":prior_rates["sample"],
        "prior_year_same_month_source_fixture_ids":prior_rates["ids"],
        "latest_season_league_home_avg":latest_rates["home"],
        "latest_season_league_away_avg":latest_rates["away"],
        "latest_season_league_total_avg":latest_rates["total"],
        "latest_season_league_sample_n":latest_rates["sample"],
        "latest_season_source_fixture_ids":latest_rates["ids"],
        "pre_fixture_league_goal_avg":latest_rates["total"],
        "current_vs_2y_goal_environment_pct":current_vs_2y,
        "current_vs_prior_year_same_month_pct":current_vs_prior,
        "latest_season_vs_2y_goal_environment_pct":current_vs_2y,
        "goal_context_direction":direction,
        "home_historical_home_scoring_avg":home_history["scoring"],
        "home_historical_home_conceding_avg":home_history["conceding"],
        "home_historical_home_sample_n":home_history["sample"],
        "home_historical_home_source_fixture_ids":home_history["ids"],
        "away_historical_away_scoring_avg":away_history["scoring"],
        "away_historical_away_conceding_avg":away_history["conceding"],
        "away_historical_away_sample_n":away_history["sample"],
        "away_historical_away_source_fixture_ids":away_history["ids"],
        "latest_season_home_team_home_scoring_avg":home_latest["scoring"],
        "latest_season_home_team_home_conceding_avg":home_latest["conceding"],
        "latest_season_home_team_home_sample_n":home_latest["sample"],
        "latest_season_home_team_home_source_fixture_ids":home_latest["ids"],
        "latest_season_away_team_away_scoring_avg":away_latest["scoring"],
        "latest_season_away_team_away_conceding_avg":away_latest["conceding"],
        "latest_season_away_team_away_sample_n":away_latest["sample"],
        "latest_season_away_team_away_source_fixture_ids":away_latest["ids"],
        # These research-only measures have no locked derivation in the current
        # report definition. Keep them unavailable rather than inventing a formula.
        "historical_goal_consensus":"UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED",
        "historical_consensus_spread":"UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED",
        "historical_consensus_strength":"UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED",
        "potential_total_goals_research_range":"UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED",
        "historical_goal_evidence_quality":"UNAVAILABLE: RESEARCH_ONLY_QA_RULE_NOT_LOCKED",
        "goal_context_confidence":"UNAVAILABLE: CONFIDENCE_THRESHOLD_NOT_LOCKED",
        "goal_context_history_source":"FootyStats league-matches exact provider league/team/match IDs",
        "goal_context_cutoff_utc":kickoff.isoformat(),
        "goal_context_window_start_utc":history_start.isoformat(),
        "goal_context_window_end_utc":kickoff.isoformat()
    }
