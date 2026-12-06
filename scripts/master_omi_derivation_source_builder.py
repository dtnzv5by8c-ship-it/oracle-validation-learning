"""Build exact, point-in-time source artefacts for approved OMI derived fields.

This module does not call a provider. It persists source responses that the governed
50-league producer has already fetched, with explicit completeness and chronology
manifests for the downstream OMI calculations.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping


DERIVATION_CSV_HEADERS = {
    "data/league_form/current_roster.csv": [
        "roster_snapshot_id", "provider_league_id", "league_season_id",
        "provider_team_id", "team_name", "roster_status", "source_sha256",
    ],
    "data/league_form/current_roster_manifest.csv": [
        "target_fixture_id", "provider_league_id", "league_season_id",
        "target_kickoff_utc", "roster_snapshot_id", "expected_team_count",
        "observed_team_count", "pagination_complete", "status", "source_sha256",
        "max_time_utc", "retrieved_utc",
    ],
    "data/league_form/current_fixture_match_history.csv": [
        "provider_match_id", "kickoff_utc", "home_team_id", "away_team_id",
        "home_goals", "away_goals", "status", "source_season_id",
        "match_snapshot_id", "provider_league_id", "league_season_id",
        "max_time_utc", "retrieved_utc",
    ],
    "data/league_form/current_fixture_match_manifest.csv": [
        "target_fixture_id", "provider_league_id", "league_season_id",
        "target_kickoff_utc", "match_snapshot_id", "expected_match_count",
        "observed_match_count", "pagination_complete", "status", "source_sha256",
        "max_time_utc", "retrieved_utc",
    ],
    "data/team_o15/season_league_map.csv": [
        "provider_league_id", "league_season_id", "catalogue_retrieved_utc",
        "source_sha256", "status",
    ],
    "data/team_o15/two_year_scorelines.csv": [
        "provider_match_id", "kickoff_utc", "home_team_id", "away_team_id",
        "home_goals", "away_goals", "status", "source_season_id",
        "history_snapshot_id", "provider_league_id",
    ],
    "data/team_o15/two_year_history_manifest.csv": [
        "target_fixture_id", "provider_league_id", "league_season_id",
        "target_kickoff_utc", "history_snapshot_id", "status",
        "pagination_complete", "complete_two_year_window", "expected_match_count",
        "observed_match_count", "window_start_utc", "window_end_utc",
        "max_time_utc", "retrieved_utc", "source_sha256",
    ],
}


def _s(value: Any) -> str:
    return str(value if value is not None else "").strip()


def _utc(value: Any) -> datetime | None:
    raw = _s(value)
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _iso_from_unix(value: Any) -> str:
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError):
        return ""


def _canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _two_years_before(value: datetime) -> datetime:
    try:
        return value.replace(year=value.year - 2)
    except ValueError:
        return value.replace(year=value.year - 2, month=2, day=28)


def _match_id(row: Mapping[str, Any]) -> str:
    return _s(row.get("id") or row.get("match_id") or row.get("fixture_id"))


def _team_ids(row: Mapping[str, Any]) -> tuple[str, str]:
    return _s(row.get("homeID") or row.get("home_team_id")), _s(row.get("awayID") or row.get("away_team_id"))


def _goal_value(row: Mapping[str, Any], *keys: str) -> str:
    for key in keys:
        value = row.get(key)
        if value not in (None, ""):
            try:
                number = float(value)
            except (TypeError, ValueError):
                return ""
            if number < 0 or not number.is_integer():
                return ""
            return str(int(number))
    return ""


def _status(row: Mapping[str, Any]) -> str:
    return _s(row.get("status")).lower()


def _normalised_match(row: Mapping[str, Any]) -> dict[str, str]:
    kickoff = _iso_from_unix(row.get("date_unix"))
    if not kickoff:
        kickoff = _s(row.get("kickoff_utc"))
    home_id, away_id = _team_ids(row)
    return {
        "provider_match_id": _match_id(row),
        "kickoff_utc": kickoff,
        "home_team_id": home_id,
        "away_team_id": away_id,
        "home_goals": _goal_value(row, "homeGoalCount", "home_goals"),
        "away_goals": _goal_value(row, "awayGoalCount", "away_goals"),
        "status": _status(row),
        "source_season_id": _s(row.get("oracle_source_season_id") or row.get("source_season_id")),
    }


def build_master_omi_derivation_sources(
    *,
    spine_rows: Iterable[Mapping[str, Any]],
    provider_league_id_by_season: Mapping[str, str],
    catalogue_retrieved_utc: str,
    catalogue_source_sha256: str,
    team_cache: Mapping[tuple[str, str], Mapping[str, Any]],
    matches_by_provider_season: Mapping[str, list[Mapping[str, Any]]],
    history_seasons_by_current: Mapping[str, list[str]],
    season_matches_by_current: Mapping[str, list[Mapping[str, Any]]],
    match_history_pagination_complete: Mapping[str, bool],
    history_retrieved_utc: str,
) -> dict[str, list[dict[str, Any]]]:
    """Return the seven CSV artefacts consumed by Master OMI.

    Roster snapshots are selected by exact provider season and UTC fixture date.
    The same source match archive is filtered independently before each target
    kickoff by the downstream calculation. No team-name/date joins are performed.
    """
    spine = list(spine_rows)
    catalogue_time = _utc(catalogue_retrieved_utc)
    history_time = _utc(history_retrieved_utc)
    if not spine or catalogue_time is None or history_time is None or not catalogue_source_sha256:
        raise ValueError("OMI_DERIVATION_SOURCE_INPUTS_MISSING")
    fixture_ids = [_s(row.get("fixture_id")) for row in spine]
    if any(not value for value in fixture_ids) or len(fixture_ids) != len(set(fixture_ids)):
        raise ValueError("OMI_DERIVATION_SPINE_FIXTURE_ID_INVALID")

    roster_rows: list[dict[str, Any]] = []
    roster_manifests: list[dict[str, Any]] = []
    league_match_rows: list[dict[str, Any]] = []
    league_match_manifests: list[dict[str, Any]] = []
    season_map_rows: list[dict[str, Any]] = []
    team_o15_rows: list[dict[str, Any]] = []
    team_o15_manifests: list[dict[str, Any]] = []

    current_seasons = sorted({_s(row.get("league_season_id")) for row in spine})
    for season_id in current_seasons:
        league_id = _s(provider_league_id_by_season.get(season_id))
        season_map_rows.append({
            "provider_league_id": league_id,
            "league_season_id": season_id,
            "catalogue_retrieved_utc": catalogue_retrieved_utc,
            "source_sha256": catalogue_source_sha256,
            "status": "VERIFIED_DIRECT_PROVIDER" if league_id and catalogue_time else "BLOCKED_PROVIDER_LEAGUE_ID_NOT_IN_CATALOGUE",
        })

    # Persist each full roster snapshot once, then bind it to every exact fixture
    # that consumes the same (season, UTC date, cutoff) snapshot.
    roster_snapshot_cache: dict[tuple[str, str], tuple[str, dict[str, Any]]] = {}
    for fixture in spine:
        fixture_id = _s(fixture.get("fixture_id"))
        season_id = _s(fixture.get("league_season_id"))
        league_id = _s(provider_league_id_by_season.get(season_id))
        kickoff = _utc(fixture.get("kickoff_utc"))
        date_key = _s(fixture.get("date"))
        cache_key = (season_id, date_key)
        snapshot = team_cache.get(cache_key)
        if not snapshot:
            roster_manifests.append({
                "target_fixture_id": fixture_id,
                "provider_league_id": league_id,
                "league_season_id": season_id,
                "target_kickoff_utc": _s(fixture.get("kickoff_utc")),
                "status": "BLOCKED_ROSTER_SNAPSHOT_MISSING",
                "pagination_complete": "FALSE",
                "expected_team_count": 0,
                "observed_team_count": 0,
                "roster_snapshot_id": "",
                "source_sha256": "",
                "max_time_utc": "",
                "retrieved_utc": "",
            })
            continue

        if cache_key not in roster_snapshot_cache:
            teams = list(snapshot.get("teams") or [])
            cut = snapshot.get("cut")
            retrieved = _s(snapshot.get("retrieved_utc"))
            source_hash = _canonical_hash(teams)
            roster_snapshot_id = "FSROSTER:" + _canonical_hash({
                "season_id": season_id, "date": date_key, "cut": cut, "source_sha256": source_hash,
            })
            team_ids = [_s(team.get("id")) for team in teams if isinstance(team, Mapping)]
            expected_count = int(snapshot.get("expected_team_count") or len(teams))
            unique_complete = (
                bool(teams)
                and len(team_ids) == len(teams)
                and all(team_ids)
                and len(set(team_ids)) == len(team_ids)
                and expected_count == len(teams)
                and bool(snapshot.get("pagination_complete"))
            )
            roster_snapshot_cache[cache_key] = (roster_snapshot_id, {
                "teams": teams,
                "cut": cut,
                "retrieved_utc": retrieved,
                "source_sha256": source_hash,
                "expected_team_count": expected_count,
                "observed_team_count": len(teams),
                "pagination_complete": bool(snapshot.get("pagination_complete")),
                "complete": unique_complete,
            })
            if unique_complete:
                for team in teams:
                    roster_rows.append({
                        "roster_snapshot_id": roster_snapshot_id,
                        "provider_league_id": league_id,
                        "league_season_id": season_id,
                        "provider_team_id": _s(team.get("id")),
                        "team_name": _s(team.get("name") or team.get("full_name") or team.get("english_name")),
                        "roster_status": "DIRECT_PROVIDER",
                        "source_sha256": source_hash,
                    })

        roster_snapshot_id, meta = roster_snapshot_cache[cache_key]
        cut = meta.get("cut")
        try:
            cut_utc = datetime.fromtimestamp(float(cut), tz=timezone.utc).isoformat()
        except (TypeError, ValueError, OverflowError):
            cut_utc = ""
        roster_ok = (
            bool(league_id)
            and meta["complete"]
            and kickoff is not None
            and _utc(cut_utc) is not None
            and _utc(cut_utc) < kickoff
            and _utc(meta["retrieved_utc"]) is not None
            and _utc(meta["retrieved_utc"]) < kickoff
        )
        roster_manifests.append({
            "target_fixture_id": fixture_id,
            "provider_league_id": league_id,
            "league_season_id": season_id,
            "target_kickoff_utc": _s(fixture.get("kickoff_utc")),
            "roster_snapshot_id": roster_snapshot_id,
            "expected_team_count": meta["expected_team_count"],
            "observed_team_count": meta["observed_team_count"],
            "pagination_complete": "TRUE" if meta["pagination_complete"] else "FALSE",
            "status": "VERIFIED_COMPLETE" if roster_ok else "BLOCKED_ROSTER_NOT_COMPLETE_OR_NOT_PRE_KICKOFF",
            "source_sha256": meta["source_sha256"],
            "max_time_utc": cut_utc,
            "retrieved_utc": meta["retrieved_utc"],
        })

    # Current-season match snapshot for Last-5 league cohort rankings. It is shared
    # per exact provider season; each fixture applies its own strict kickoff cutoff.
    current_match_snapshot: dict[str, tuple[str, dict[str, Any]]] = {}
    for season_id in current_seasons:
        league_id = _s(provider_league_id_by_season.get(season_id))
        raw_matches = list(matches_by_provider_season.get(season_id) or [])
        normalised = [_normalised_match(row) for row in raw_matches]
        match_ids = [row["provider_match_id"] for row in normalised]
        all_identity = (
            bool(raw_matches)
            and all(row["provider_match_id"] and row["kickoff_utc"] and row["home_team_id"] and row["away_team_id"]
                    and row["home_team_id"] != row["away_team_id"] for row in normalised)
            and len(match_ids) == len(set(match_ids))
            and all(row["status"] not in {"complete", "completed", "finished"} or
                    (row["home_goals"] != "" and row["away_goals"] != "") for row in normalised)
        )
        source_hash = _canonical_hash(raw_matches)
        snapshot_id = "FSCURRENTMATCH:" + _canonical_hash({
            "season_id": season_id, "source_sha256": source_hash,
        })
        complete = bool(
            league_id and all_identity and match_history_pagination_complete.get(season_id, False)
            and history_time is not None and catalogue_time is not None
        )
        current_match_snapshot[season_id] = (snapshot_id, {
            "rows": normalised,
            "raw_count": len(raw_matches),
            "source_sha256": source_hash,
            "complete": complete,
        })
        if complete:
            for row in normalised:
                league_match_rows.append({
                    **row,
                    "match_snapshot_id": snapshot_id,
                    "provider_league_id": league_id,
                    "league_season_id": season_id,
                    "max_time_utc": history_retrieved_utc,
                    "retrieved_utc": history_retrieved_utc,
                })

    for fixture in spine:
        fixture_id = _s(fixture.get("fixture_id"))
        season_id = _s(fixture.get("league_season_id"))
        league_id = _s(provider_league_id_by_season.get(season_id))
        kickoff = _utc(fixture.get("kickoff_utc"))
        snapshot_id, meta = current_match_snapshot.get(season_id, ("", {"rows": [], "raw_count": 0, "source_sha256": "", "complete": False}))
        ok = bool(
            meta["complete"] and kickoff is not None and history_time is not None
            and history_time < kickoff and meta["raw_count"] == len(meta["rows"])
        )
        league_match_manifests.append({
            "target_fixture_id": fixture_id,
            "provider_league_id": league_id,
            "league_season_id": season_id,
            "target_kickoff_utc": _s(fixture.get("kickoff_utc")),
            "match_snapshot_id": snapshot_id,
            "expected_match_count": meta["raw_count"],
            "observed_match_count": len(meta["rows"]),
            "pagination_complete": "TRUE" if meta["complete"] else "FALSE",
            "status": "VERIFIED_COMPLETE" if ok else "BLOCKED_CURRENT_SEASON_MATCH_SNAPSHOT_INCOMPLETE",
            "source_sha256": meta["source_sha256"],
            "max_time_utc": history_retrieved_utc,
            "retrieved_utc": history_retrieved_utc,
        })

    # Two-year exact-team scoreline history. The same immutable source archive is
    # shared by fixtures in a season, while each fixture receives its own two-year
    # window and point-in-time manifest.
    o15_snapshot_by_season: dict[str, tuple[str, dict[str, Any]]] = {}
    for season_id in current_seasons:
        league_id = _s(provider_league_id_by_season.get(season_id))
        raw_matches = list(season_matches_by_current.get(season_id) or [])
        normalised = [_normalised_match(row) for row in raw_matches]
        ids = [row["provider_match_id"] for row in normalised]
        history_ids = list(history_seasons_by_current.get(season_id) or [])
        source_complete = bool(
            league_id
            and season_id in history_ids
            and history_ids
            and all(match_history_pagination_complete.get(hist_id, False) for hist_id in history_ids)
            and all(_s(provider_league_id_by_season.get(hist_id)) == league_id for hist_id in history_ids)
            and all(row["provider_match_id"] and row["kickoff_utc"] and row["home_team_id"] and row["away_team_id"]
                    and row["home_team_id"] != row["away_team_id"] for row in normalised)
            and len(ids) == len(set(ids))
            and all(row["status"] not in {"complete", "completed", "finished"} or
                    (row["home_goals"] != "" and row["away_goals"] != "") for row in normalised)
        )
        source_hash = _canonical_hash(raw_matches)
        snapshot_id = "FSTWOYEAR:" + _canonical_hash({
            "season_id": season_id, "history_season_ids": sorted(history_ids), "source_sha256": source_hash,
        })
        o15_snapshot_by_season[season_id] = (snapshot_id, {
            "rows": normalised,
            "raw_count": len(raw_matches),
            "source_sha256": source_hash,
            "source_complete": source_complete,
        })
        if source_complete:
            for row in normalised:
                team_o15_rows.append({
                    **row,
                    "history_snapshot_id": snapshot_id,
                    "provider_league_id": league_id,
                })

    for fixture in spine:
        fixture_id = _s(fixture.get("fixture_id"))
        season_id = _s(fixture.get("league_season_id"))
        league_id = _s(provider_league_id_by_season.get(season_id))
        kickoff = _utc(fixture.get("kickoff_utc"))
        snapshot_id, meta = o15_snapshot_by_season.get(season_id, ("", {"rows": [], "raw_count": 0, "source_sha256": "", "source_complete": False}))
        window_start = _two_years_before(kickoff) if kickoff else None
        earliest = min((_utc(row.get("kickoff_utc")) for row in meta["rows"] if _utc(row.get("kickoff_utc"))), default=None)
        coverage_ok = bool(window_start and earliest and earliest <= window_start)
        manifest_ok = bool(
            meta["source_complete"] and coverage_ok and kickoff is not None
            and history_time is not None and history_time < kickoff
            and len(meta["rows"]) == meta["raw_count"]
        )
        team_o15_manifests.append({
            "target_fixture_id": fixture_id,
            "provider_league_id": league_id,
            "league_season_id": season_id,
            "target_kickoff_utc": _s(fixture.get("kickoff_utc")),
            "history_snapshot_id": snapshot_id,
            "status": "VERIFIED_COMPLETE_TWO_YEAR_HISTORY" if manifest_ok else "BLOCKED_TWO_YEAR_HISTORY_NOT_COMPLETE_OR_NOT_PRE_KICKOFF",
            "pagination_complete": "TRUE" if meta["source_complete"] else "FALSE",
            "complete_two_year_window": "TRUE" if coverage_ok else "FALSE",
            "expected_match_count": meta["raw_count"],
            "observed_match_count": len(meta["rows"]),
            "window_start_utc": window_start.isoformat() if window_start else "",
            "window_end_utc": history_retrieved_utc,
            "max_time_utc": history_retrieved_utc,
            "retrieved_utc": history_retrieved_utc,
            "source_sha256": meta["source_sha256"],
        })

    return {
        "data/league_form/current_roster.csv": roster_rows,
        "data/league_form/current_roster_manifest.csv": roster_manifests,
        "data/league_form/current_fixture_match_history.csv": league_match_rows,
        "data/league_form/current_fixture_match_manifest.csv": league_match_manifests,
        "data/team_o15/season_league_map.csv": season_map_rows,
        "data/team_o15/two_year_scorelines.csv": team_o15_rows,
        "data/team_o15/two_year_history_manifest.csv": team_o15_manifests,
    }
