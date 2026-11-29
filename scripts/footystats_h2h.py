"""Strict, exact-ID two-year H2H calculations for Master OMI."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable, Mapping


def _utc(value: Any) -> datetime:
    if isinstance(value, datetime):
        parsed=value
    else:
        parsed=datetime.fromisoformat(str(value).replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("H2H kickoff and historical match times must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _two_years_before(kickoff: datetime) -> datetime:
    try:
        return kickoff.replace(year=kickoff.year-2)
    except ValueError:
        # Leap day -> February 28 in a non-leap year.
        return kickoff.replace(year=kickoff.year-2,month=2,day=28)


def summarize_h2h(
    records: Iterable[Mapping[str, Any]],
    *,
    target_home_id: str,
    target_away_id: str,
    target_home_name: str,
    target_away_name: str,
    kickoff_utc: Any,
    max_meetings: int = 5,
) -> dict[str, Any]:
    """Return the latest same-league, exact-team meetings in a strict 2-year window.

    Each record is already scoped to the exact provider competition/league. It must
    carry provider home/away team IDs, a timestamp, final scores and source Fixture ID.
    Historical venue order is normalised to the target fixture's scheduled home/away.
    """
    if max_meetings != 5:
        raise ValueError("Master OMI H2H lock requires a maximum of five meetings")
    home_id=str(target_home_id).strip()
    away_id=str(target_away_id).strip()
    if not home_id or not away_id or home_id==away_id:
        raise ValueError("H2H target provider Team IDs must be present and distinct")

    kickoff=_utc(kickoff_utc)
    start=_two_years_before(kickoff)
    selected_by_id: dict[str, dict[str, Any]]={}

    for record in records:
        match_id=str(record.get("fixture_id") or "").strip()
        if not match_id:
            continue
        # FootyStats identifies final matches as status="complete".
        # A score value alone (especially 0-0) is not proof a match finished.
        if str(record.get("status") or "").strip().lower() != "complete":
            continue
        match_time=_utc(record.get("timestamp"))
        if match_time>=kickoff or match_time<start:
            continue

        provider_home_id=str(record.get("home_team_id") or "").strip()
        provider_away_id=str(record.get("away_team_id") or "").strip()
        if (provider_home_id,provider_away_id)==(home_id,away_id):
            target_home_goals=float(record["home_goals"])
            target_away_goals=float(record["away_goals"])
        elif (provider_home_id,provider_away_id)==(away_id,home_id):
            target_home_goals=float(record["away_goals"])
            target_away_goals=float(record["home_goals"])
        else:
            continue

        if (
            target_home_goals<0 or target_away_goals<0
            or not target_home_goals.is_integer() or not target_away_goals.is_integer()
        ):
            continue

        canonical={
            "timestamp":match_time,
            "home_goals":int(target_home_goals),
            "away_goals":int(target_away_goals),
            "fixture_id":match_id,
            "source_season_id":str(record.get("source_season_id") or "")
        }
        previous=selected_by_id.get(match_id)
        if previous and previous!=canonical:
            raise ValueError(f"Duplicate H2H source Fixture ID {match_id} has conflicting values")
        selected_by_id[match_id]=canonical

    rows=sorted(selected_by_id.values(),key=lambda x:(x["timestamp"],x["fixture_id"]),reverse=True)[:5]
    sample=len(rows)
    if sample==0:
        return {
            "sample":0,"home_wins":"UNAVAILABLE","draws":"UNAVAILABLE","away_wins":"UNAVAILABLE",
            "btts_pct":"UNAVAILABLE","over25_pct":"UNAVAILABLE","avg_goals":"UNAVAILABLE",
            "current_home_avg_goals":"UNAVAILABLE","current_away_avg_goals":"UNAVAILABLE",
            "last_meeting_utc":"UNAVAILABLE","history_window":"UNAVAILABLE",
            "goal_trend":"INSUFFICIENT_SAMPLE","last5_summary":"UNAVAILABLE",
            "source_fixture_ids":"","source_season_ids":"",
            "status":"UNAVAILABLE_NO_AUTHORITATIVE_H2H"
        }

    totals=[r["home_goals"]+r["away_goals"] for r in rows]  # newest -> oldest
    home_avg=sum(r["home_goals"] for r in rows)/sample
    away_avg=sum(r["away_goals"] for r in rows)/sample
    avg_total=sum(totals)/sample

    if sample<4:
        trend="INSUFFICIENT_SAMPLE"
    else:
        latest_three_avg=sum(totals[:3])/3
        older_avg=sum(totals[3:])/len(totals[3:])
        delta=latest_three_avg-older_avg
        trend="RISING" if delta>=0.50 else "FALLING" if delta<=-0.50 else "STABLE"

    oldest_to_newest=list(reversed(rows))
    score_summary=[]
    for row in oldest_to_newest:
        played=row["timestamp"].date().isoformat()
        score_summary.append(
            f"{played} {target_home_name} {row['home_goals']}-{row['away_goals']} {target_away_name}"
        )
    history_window=(
        oldest_to_newest[0]["timestamp"].date().isoformat()
        +" to "+
        oldest_to_newest[-1]["timestamp"].date().isoformat()
    )
    return {
        "sample":sample,
        "home_wins":sum(r["home_goals"]>r["away_goals"] for r in rows),
        "draws":sum(r["home_goals"]==r["away_goals"] for r in rows),
        "away_wins":sum(r["home_goals"]<r["away_goals"] for r in rows),
        "btts_pct":100*sum(r["home_goals"]>0 and r["away_goals"]>0 for r in rows)/sample,
        "over25_pct":100*sum(r["home_goals"]+r["away_goals"]>2.5 for r in rows)/sample,
        "avg_goals":avg_total,
        "current_home_avg_goals":home_avg,
        "current_away_avg_goals":away_avg,
        "last_meeting_utc":rows[0]["timestamp"].isoformat(),
        "history_window":history_window,
        "goal_trend":trend,
        "last5_summary":"\n".join(score_summary),
        "source_fixture_ids":"|".join(r["fixture_id"] for r in oldest_to_newest),
        "source_season_ids":"|".join(dict.fromkeys(r["source_season_id"] for r in oldest_to_newest if r["source_season_id"])),
        "status":"VERIFIED_PRE_KICKOFF"
    }
