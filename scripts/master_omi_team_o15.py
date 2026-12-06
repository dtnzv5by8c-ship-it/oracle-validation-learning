"""Exact provider-Team-ID rolling two-year Team Over 1.5 derivation.

The input scoreline archive must cover the complete two-year league window and
must have been captured as one complete paginated source snapshot strictly before
the target fixture kickoff. Each historical result is separately filtered to the
fixture's exact two-year interval and kickoff cutoff. No team-name joins or GF/M
approximations are permitted.
"""
from __future__ import annotations

import calendar
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping


def _norm(value: Any) -> str:
    return str(value if value is not None else "").strip()


def _utc(value: Any) -> datetime | None:
    raw = _norm(value)
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _goals(value: Any) -> int | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if parsed < 0 or not parsed.is_integer():
        return None
    return int(parsed)


def _two_years_before(value: datetime) -> datetime:
    try:
        return value.replace(year=value.year - 2)
    except ValueError:
        return value.replace(year=value.year - 2, month=2, day=28)


def _unavailable(fixture: Mapping[str, Any], reason: str) -> dict[str, Any]:
    return {
        "Fixture ID": _norm(fixture.get("fixture_id")),
        "FootyStats Home Team O1.5 %": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "FootyStats Away Team O1.5 %": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "Home Team O1.5 Sample N": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "Away Team O1.5 Sample N": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "Home Team O1.5 Source Fixture IDs": "",
        "Away Team O1.5 Source Fixture IDs": "",
        "Team O1.5 Derivation Status": "BLOCKED",
        "Team O1.5 Block Reason": reason,
    }


def build_team_o15_rows(
    spine_rows: Iterable[Mapping[str, Any]],
    season_league_map_rows: Iterable[Mapping[str, Any]],
    history_manifest_rows: Iterable[Mapping[str, Any]],
    history_match_rows: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Derive one current row per fixture only from a complete PIT scoreline archive."""
    spine = list(spine_rows)
    season_maps: dict[str, Mapping[str, Any]] = {}
    for row in season_league_map_rows:
        season_id = _norm(row.get("league_season_id"))
        if not season_id or season_id in season_maps:
            raise ValueError("TEAM_O15_BLOCKED_DUPLICATE_OR_MISSING_SEASON_MAP")
        season_maps[season_id] = row

    manifests: dict[str, Mapping[str, Any]] = {}
    for row in history_manifest_rows:
        fixture_id = _norm(row.get("target_fixture_id"))
        if not fixture_id or fixture_id in manifests:
            raise ValueError("TEAM_O15_BLOCKED_DUPLICATE_OR_MISSING_HISTORY_MANIFEST")
        manifests[fixture_id] = row

    matches_by_snapshot: dict[str, list[Mapping[str, Any]]] = {}
    seen_source_ids: set[tuple[str, str]] = set()
    for row in history_match_rows:
        snapshot_id = _norm(row.get("history_snapshot_id"))
        league_id = _norm(row.get("provider_league_id"))
        match_id = _norm(row.get("provider_match_id"))
        if not snapshot_id or not league_id or not match_id:
            raise ValueError("TEAM_O15_BLOCKED_SOURCE_MATCH_IDENTITY_MISSING")
        key = (snapshot_id, match_id)
        if key in seen_source_ids:
            raise ValueError(f"TEAM_O15_BLOCKED_DUPLICATE_SOURCE_MATCH_ID:{match_id}")
        seen_source_ids.add(key)
        matches_by_snapshot.setdefault(snapshot_id, []).append(row)

    output = []
    seen_fixture_ids = set()
    for fixture in spine:
        fixture_id = _norm(fixture.get("fixture_id"))
        if not fixture_id or fixture_id in seen_fixture_ids:
            raise ValueError("TEAM_O15_BLOCKED_DUPLICATE_OR_MISSING_FIXTURE_ID")
        seen_fixture_ids.add(fixture_id)
        kickoff = _utc(fixture.get("kickoff_utc"))
        if kickoff is None:
            output.append(_unavailable(fixture, "FIXTURE_KICKOFF_INVALID"))
            continue

        season_id = _norm(fixture.get("league_season_id"))
        season_map = season_maps.get(season_id)
        if not season_map:
            output.append(_unavailable(fixture, "EXACT_PROVIDER_LEAGUE_SEASON_CROSSWALK_NOT_PERSISTED"))
            continue
        provider_league_id = _norm(season_map.get("provider_league_id"))
        catalog_retrieved = _utc(season_map.get("catalogue_retrieved_utc"))
        if (
            _norm(season_map.get("status")).upper() != "VERIFIED_DIRECT_PROVIDER"
            or not provider_league_id
            or not _norm(season_map.get("source_sha256"))
            or catalog_retrieved is None
            or catalog_retrieved >= kickoff
        ):
            output.append(_unavailable(fixture, "PROVIDER_LEAGUE_SEASON_CROSSWALK_NOT_POINT_IN_TIME_VERIFIED"))
            continue

        manifest = manifests.get(fixture_id)
        if not manifest:
            output.append(_unavailable(fixture, "TWO_YEAR_EXACT_PROVIDER_TEAM_SCORELINE_HISTORY_NOT_PERSISTED"))
            continue
        try:
            expected = int(_norm(manifest.get("expected_match_count")))
            observed = int(_norm(manifest.get("observed_match_count")))
        except (TypeError, ValueError):
            expected = observed = -1
        max_time = _utc(manifest.get("max_time_utc"))
        retrieved = _utc(manifest.get("retrieved_utc"))
        window_start = _utc(manifest.get("window_start_utc"))
        window_end = _utc(manifest.get("window_end_utc"))
        start_required = _two_years_before(kickoff)
        if (
            _norm(manifest.get("status")) != "VERIFIED_COMPLETE_TWO_YEAR_HISTORY"
            or not _norm(manifest.get("source_sha256"))
            or not _truth(manifest.get("pagination_complete"))
            or not _truth(manifest.get("complete_two_year_window"))
            or expected <= 0 or expected != observed
            or _norm(manifest.get("target_fixture_id")) != fixture_id
            or _norm(manifest.get("provider_league_id")) != provider_league_id
            or _utc(manifest.get("target_kickoff_utc")) != kickoff
            # The current producer captures one complete paginated history snapshot
            # before the target fixture. Its capture timestamp need not be fabricated
            # to kickoff-minus-one-second; every included result is independently
            # filtered to [two_year_start, target_kickoff) below.
            or max_time is None or max_time >= kickoff
            or retrieved is None or retrieved >= kickoff
            or window_start is None or window_start > start_required
            or window_end is None or window_end < max_time
        ):
            output.append(_unavailable(fixture, "TWO_YEAR_HISTORY_NOT_COMPLETE_OR_NOT_POINT_IN_TIME_VERIFIED"))
            continue

        history_snapshot_id = _norm(manifest.get("history_snapshot_id"))
        if not history_snapshot_id:
            output.append(_unavailable(fixture, "TWO_YEAR_HISTORY_SNAPSHOT_ID_MISSING"))
            continue
        history = matches_by_snapshot.get(history_snapshot_id, [])
        if len(history) != observed:
            output.append(_unavailable(fixture, "TWO_YEAR_HISTORY_ROW_COUNT_OR_MANIFEST_MISMATCH"))
            continue

        def team_metric(team_id: str):
            selected = []
            for match in history:
                if _norm(match.get("provider_league_id")) != provider_league_id:
                    continue
                if _norm(match.get("status")).lower() not in {"complete", "completed", "finished"}:
                    continue
                match_time = _utc(match.get("kickoff_utc"))
                if match_time is None or not (start_required <= match_time < kickoff):
                    continue
                if _norm(match.get("home_team_id")) != team_id and _norm(match.get("away_team_id")) != team_id:
                    continue
                home_goals = _goals(match.get("home_goals"))
                away_goals = _goals(match.get("away_goals"))
                if home_goals is None or away_goals is None:
                    continue
                own_goals = home_goals if _norm(match.get("home_team_id")) == team_id else away_goals
                selected.append((_norm(match.get("provider_match_id")), match_time, own_goals))
            selected.sort(key=lambda item: (item[1], item[0]))
            if not selected:
                return None
            n = len(selected)
            over15 = sum(1 for _mid, _time, goals in selected if goals >= 2)
            return {
                "pct": round(over15 / n * 100.0, 6),
                "sample_n": n,
                "fixture_ids": "|".join(mid for mid, _time, _goals_value in selected),
            }

        home_id = _norm(fixture.get("provider_home_id"))
        away_id = _norm(fixture.get("provider_away_id"))
        if not home_id or not away_id or home_id == away_id:
            output.append(_unavailable(fixture, "FIXTURE_TEAM_IDS_INVALID"))
            continue
        home = team_metric(home_id)
        away = team_metric(away_id)
        if home is None or away is None:
            output.append(_unavailable(fixture, "NO_QUALIFYING_TWO_YEAR_TEAM_SCORELINE_SAMPLE"))
            continue
        output.append({
            "Fixture ID": fixture_id,
            "FootyStats Home Team O1.5 %": home["pct"],
            "FootyStats Away Team O1.5 %": away["pct"],
            "Home Team O1.5 Sample N": home["sample_n"],
            "Away Team O1.5 Sample N": away["sample_n"],
            "Home Team O1.5 Source Fixture IDs": home["fixture_ids"],
            "Away Team O1.5 Source Fixture IDs": away["fixture_ids"],
            "Team O1.5 Derivation Status": "VALIDATED_DERIVED_TWO_YEAR_EXACT_TEAM_SCORELINES",
            "Team O1.5 Block Reason": "",
        })
    return output


def _truth(value: Any) -> bool:
    return _norm(value).lower() in {"true", "1", "yes"}
