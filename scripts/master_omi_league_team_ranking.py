"""Full-cohort, point-in-time league Last-5 form ranking for Master OMI.

Requires an independently captured, complete paginated provider team roster and
matching completed league-match history for each exact provider league/season.
It intentionally does not rank only teams that appear in the upcoming fixture
spine.
"""
from __future__ import annotations

import math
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


def _truth(value: Any) -> bool:
    return _norm(value).lower() in {"true", "1", "yes", "complete", "verified"}


def _goals(value: Any) -> int | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(parsed) or parsed < 0 or not parsed.is_integer():
        return None
    return int(parsed)


def _blocked(fixture: Mapping[str, Any], reason: str, roster_n: int = 0, valid_n: int = 0) -> dict[str, Any]:
    return {
        "Fixture ID": _norm(fixture.get("fixture_id")),
        "League Season ID": _norm(fixture.get("league_season_id")),
        "Provider League ID": _norm(fixture.get("provider_league_id")),
        "League": _norm(fixture.get("league_code")),
        "Fixture": _norm(fixture.get("home_team")) + " v " + _norm(fixture.get("away_team")),
        "Kickoff UTC": _norm(fixture.get("kickoff_utc")),
        "League Recent Avg Goals (Team-Form)": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "League Form Sample (Teams)": valid_n if roster_n > 0 else (reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason),
        "League Roster Size": roster_n,
        "Home Form Rank (League)": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "Home Form Tier": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "Away Form Rank (League)": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "Away Form Tier": reason if reason.startswith("UNAVAILABLE:") else "UNAVAILABLE: " + reason,
        "Status": "BLOCKED",
        "Reason": reason,
        "Roster Snapshot ID": "",
        "Match Snapshot ID": "",
        "Roster Team IDs": "",
        "Roster Source SHA256": "",
        "Match Source SHA256": "",
        "Home Last-5 Fixture IDs": "",
        "Away Last-5 Fixture IDs": "",
        "Last-5 Cutoff UTC": "",
        "Source Retrieved UTC": "",
    }


def _manifest_by_key(rows: Iterable[Mapping[str, Any]], label: str) -> dict[tuple[str, str], Mapping[str, Any]]:
    output = {}
    for row in rows:
        key = (_norm(row.get("provider_league_id")), _norm(row.get("league_season_id")))
        if not all(key) or key in output:
            raise ValueError(f"LEAGUE_FORM_BLOCKED_{label}_MANIFEST_KEY_INVALID")
        output[key] = row
    return output


def _valid_manifest(
    manifest: Mapping[str, Any] | None,
    kickoff: datetime,
    snapshot_id_key: str,
    expected_count_key: str,
    observed_count_key: str,
) -> tuple[bool, str]:
    if not manifest:
        return False, "UNAVAILABLE: COMPLETE_PROVIDER_SNAPSHOT_MANIFEST_MISSING"
    if not _truth(manifest.get("pagination_complete")):
        return False, "UNAVAILABLE: PROVIDER_PAGINATION_NOT_COMPLETE"
    if not _truth(manifest.get("status") in {"VERIFIED_COMPLETE", "COMPLETE"}):
        return False, "UNAVAILABLE: PROVIDER_SNAPSHOT_NOT_CERTIFIED_COMPLETE"
    if not _norm(manifest.get(snapshot_id_key)) or not _norm(manifest.get("source_sha256")):
        return False, "UNAVAILABLE: PROVIDER_SNAPSHOT_ID_OR_HASH_MISSING"
    try:
        expected = int(_norm(manifest.get(expected_count_key)))
        observed = int(_norm(manifest.get(observed_count_key)))
    except (TypeError, ValueError):
        return False, "UNAVAILABLE: PROVIDER_SNAPSHOT_ROW_COUNTS_MISSING"
    if expected <= 0 or expected != observed:
        return False, "UNAVAILABLE: PROVIDER_SNAPSHOT_ROW_COUNT_MISMATCH"
    max_time = _utc(manifest.get("max_time_utc"))
    retrieved = _utc(manifest.get("retrieved_utc"))
    if max_time is None or retrieved is None:
        return False, "UNAVAILABLE: PROVIDER_SNAPSHOT_CHRONOLOGY_MISSING"
    if max_time >= kickoff or retrieved >= kickoff:
        return False, "UNAVAILABLE: PROVIDER_SNAPSHOT_NOT_CAPTURED_PRE_KICKOFF"
    return True, ""


def _team_last5(
    team_id: str,
    league_id: str,
    season_id: str,
    matches: list[Mapping[str, Any]],
    kickoff: datetime,
) -> dict[str, Any] | None:
    relevant = []
    seen = set()
    for row in matches:
        if (
            _norm(row.get("provider_league_id")) != league_id
            or _norm(row.get("league_season_id")) != season_id
            or _norm(row.get("status")).lower() not in {"complete", "completed", "finished"}
        ):
            continue
        match_kickoff = _utc(row.get("kickoff_utc"))
        max_time = _utc(row.get("max_time_utc"))
        retrieved = _utc(row.get("retrieved_utc"))
        if (
            match_kickoff is None or match_kickoff >= kickoff
            or max_time is None or max_time >= kickoff
            or retrieved is None or retrieved >= kickoff
        ):
            continue
        match_id = _norm(row.get("provider_match_id"))
        if not match_id:
            continue
        home_id = _norm(row.get("home_team_id"))
        away_id = _norm(row.get("away_team_id"))
        if team_id not in {home_id, away_id}:
            continue
        hg, ag = _goals(row.get("home_goals")), _goals(row.get("away_goals"))
        if hg is None or ag is None or home_id == away_id:
            continue
        value = (match_id, match_kickoff, hg, ag, home_id, away_id)
        if match_id in seen:
            raise ValueError(f"LEAGUE_FORM_BLOCKED_DUPLICATE_MATCH_ID:{match_id}")
        seen.add(match_id)
        relevant.append(value)
    relevant.sort(key=lambda item: (item[1], item[0]), reverse=True)
    recent = relevant[:5]
    if len(recent) != 5:
        return None

    points = gf = ga = wins = draws = losses = 0
    for _match_id, _date, hg, ag, home_id, away_id in recent:
        if team_id == home_id:
            scored, conceded = hg, ag
        else:
            scored, conceded = ag, hg
        gf += scored
        ga += conceded
        if scored > conceded:
            points += 3
            wins += 1
        elif scored == conceded:
            points += 1
            draws += 1
        else:
            losses += 1
    ids = [item[0] for item in recent]
    return {
        "team_id": team_id,
        "matches_n": 5,
        "points": points,
        "ppg": points / 5.0,
        "gf": gf,
        "ga": ga,
        "gd": gf - ga,
        "gf_m": gf / 5.0,
        "ga_m": ga / 5.0,
        "form": f"W{wins}-D{draws}-L{losses}",
        "fixture_ids": ids,
    }


def _tier(rank: int, team_count: int) -> str:
    quartile = max(1, min(4, int(math.ceil(rank * 4.0 / team_count))))
    return f"Q{quartile}"


def build_league_form_rank_rows(
    spine_rows: Iterable[Mapping[str, Any]],
    roster_rows: Iterable[Mapping[str, Any]],
    roster_manifests: Iterable[Mapping[str, Any]],
    match_rows: Iterable[Mapping[str, Any]],
    match_manifests: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Calculate CP:CQ and CR:CU only from complete exact-ID provider cohorts."""
    spine = list(spine_rows)
    roster = list(roster_rows)
    matches = list(match_rows)
    roster_manifest_rows = list(roster_manifests)
    roster_manifest_by = _manifest_by_key(
        (row for row in roster_manifest_rows if not _norm(row.get("target_fixture_id"))),
        "ROSTER",
    )
    roster_manifest_by_fixture: dict[str, Mapping[str, Any]] = {}
    for row in roster_manifest_rows:
        fixture_id = _norm(row.get("target_fixture_id"))
        if not fixture_id:
            continue
        if fixture_id in roster_manifest_by_fixture:
            raise ValueError("LEAGUE_FORM_BLOCKED_ROSTER_MANIFEST_FIXTURE_ID_INVALID")
        roster_manifest_by_fixture[fixture_id] = row

    match_manifest_by_fixture: dict[str, Mapping[str, Any]] = {}
    for row in match_manifests:
        fixture_id = _norm(row.get("target_fixture_id"))
        if not fixture_id or fixture_id in match_manifest_by_fixture:
            raise ValueError("LEAGUE_FORM_BLOCKED_MATCH_MANIFEST_FIXTURE_ID_INVALID")
        match_manifest_by_fixture[fixture_id] = row

    roster_by_snapshot: dict[str, list[Mapping[str, Any]]] = {}
    for row in roster:
        snapshot_id = _norm(row.get("roster_snapshot_id"))
        if not snapshot_id:
            raise ValueError("LEAGUE_FORM_BLOCKED_ROSTER_SNAPSHOT_ID_MISSING")
        roster_by_snapshot.setdefault(snapshot_id, []).append(row)

    matches_by_snapshot: dict[str, list[Mapping[str, Any]]] = {}
    for row in matches:
        snapshot_id = _norm(row.get("match_snapshot_id"))
        if not snapshot_id:
            raise ValueError("LEAGUE_FORM_BLOCKED_MATCH_SNAPSHOT_ID_MISSING")
        matches_by_snapshot.setdefault(snapshot_id, []).append(row)

    results = []
    seen_fixture_ids = set()
    for fixture in spine:
        fid = _norm(fixture.get("fixture_id"))
        kickoff = _utc(fixture.get("kickoff_utc"))
        league_id = _norm(fixture.get("provider_league_id"))
        season_id = _norm(fixture.get("league_season_id"))
        if not fid or fid in seen_fixture_ids:
            raise ValueError("LEAGUE_FORM_BLOCKED_FIXTURE_ID_INVALID")
        seen_fixture_ids.add(fid)
        if kickoff is None:
            results.append(_blocked(fixture, "UNAVAILABLE: FIXTURE_KICKOFF_INVALID"))
            continue
        if not season_id:
            results.append(_blocked(fixture, "UNAVAILABLE: EXACT_PROVIDER_SEASON_ID_MISSING"))
            continue

        # New producer manifests bind the point-in-time roster snapshot to each
        # exact fixture. Retain legacy season-keyed manifests for older tests/data.
        roster_manifest = roster_manifest_by_fixture.get(fid)
        if roster_manifest is None:
            roster_manifest = roster_manifest_by.get((league_id, season_id))
        if not league_id:
            if roster_manifest is not None:
                manifest_season = _norm(roster_manifest.get("league_season_id"))
                manifest_league = _norm(roster_manifest.get("provider_league_id"))
                if manifest_season == season_id and manifest_league:
                    league_id = manifest_league
            if not league_id:
                season_provider_ids = {
                    _norm(row.get("provider_league_id"))
                    for row in roster_manifest_by.values()
                    if _norm(row.get("league_season_id")) == season_id
                    and _norm(row.get("provider_league_id"))
                }
                if len(season_provider_ids) == 1:
                    league_id = next(iter(season_provider_ids))
                elif len(season_provider_ids) > 1:
                    results.append(_blocked(fixture, "UNAVAILABLE: PROVIDER_SEASON_TO_LEAGUE_CROSSWALK_AMBIGUOUS"))
                    continue
                else:
                    results.append(_blocked(fixture, "UNAVAILABLE: PROVIDER_LEAGUE_SEASON_CROSSWALK_NOT_PERSISTED"))
                    continue
        # Legacy season-keyed manifests do not carry target_fixture_id. Once the
        # exact one-to-one season→league mapping is established, reselect that
        # season's manifest instead of leaving roster_manifest=None.
        if roster_manifest is None and league_id:
            roster_manifest = roster_manifest_by.get((league_id, season_id))
        match_manifest = match_manifest_by_fixture.get(fid)
        roster_ok, roster_reason = _valid_manifest(
            roster_manifest, kickoff, "roster_snapshot_id",
            "expected_team_count", "observed_team_count",
        )
        match_ok, match_reason = _valid_manifest(
            match_manifest, kickoff, "match_snapshot_id",
            "expected_match_count", "observed_match_count",
        )
        if not roster_ok:
            results.append(_blocked(fixture, roster_reason))
            continue
        if (
            _norm(roster_manifest.get("provider_league_id")) != league_id
            or _norm(roster_manifest.get("league_season_id")) != season_id
            or (_norm(roster_manifest.get("target_fixture_id")) and
                _norm(roster_manifest.get("target_fixture_id")) != fid)
            or (_norm(roster_manifest.get("target_kickoff_utc")) and
                _utc(roster_manifest.get("target_kickoff_utc")) != kickoff)
        ):
            results.append(_blocked(fixture, "UNAVAILABLE: ROSTER_SNAPSHOT_FIXTURE_OR_LEAGUE_IDENTITY_MISMATCH"))
            continue
        if not match_ok:
            results.append(_blocked(fixture, match_reason))
            continue
        if (
            _norm(match_manifest.get("provider_league_id")) != league_id
            or _norm(match_manifest.get("league_season_id")) != season_id
            or _norm(match_manifest.get("target_fixture_id")) != fid
            or _utc(match_manifest.get("target_kickoff_utc")) != kickoff
        ):
            results.append(_blocked(fixture, "UNAVAILABLE: MATCH_SNAPSHOT_FIXTURE_OR_LEAGUE_IDENTITY_MISMATCH"))
            continue

        roster_snapshot_id = _norm(roster_manifest.get("roster_snapshot_id"))
        match_snapshot_id = _norm(match_manifest.get("match_snapshot_id"))
        cohort = roster_by_snapshot.get(roster_snapshot_id, [])
        cohort = [
            row for row in cohort
            if _norm(row.get("provider_league_id")) == league_id
            and _norm(row.get("league_season_id")) == season_id
            and _norm(row.get("roster_status")).upper() == "DIRECT_PROVIDER"
        ]
        team_ids = [_norm(row.get("provider_team_id")) for row in cohort]
        expected = int(_norm(roster_manifest.get("expected_team_count")))
        if (
            len(team_ids) != expected
            or any(not team_id for team_id in team_ids)
            or len(set(team_ids)) != len(team_ids)
        ):
            results.append(_blocked(fixture, "UNAVAILABLE: FULL_LEAGUE_TEAM_ROSTER_NOT_RECONCILED", len(team_ids)))
            continue
        if (
            _norm(fixture.get("provider_home_id")) not in set(team_ids)
            or _norm(fixture.get("provider_away_id")) not in set(team_ids)
        ):
            results.append(_blocked(fixture, "UNAVAILABLE: FIXTURE_TEAMS_NOT_IN_VERIFIED_LEAGUE_ROSTER", len(team_ids)))
            continue

        season_matches = [
            row for row in matches_by_snapshot.get(match_snapshot_id, [])
            if _norm(row.get("provider_league_id")) == league_id
            and _norm(row.get("league_season_id")) == season_id
        ]
        team_forms = {}
        for team_id in team_ids:
            form = _team_last5(team_id, league_id, season_id, season_matches, kickoff)
            if form:
                team_forms[team_id] = form
        valid_n = len(team_forms)
        if valid_n != len(team_ids):
            results.append(_blocked(
                fixture,
                "UNAVAILABLE: FULL_ROSTER_LAST5_SAMPLE_INCOMPLETE",
                len(team_ids),
                valid_n,
            ))
            continue

        ordered = sorted(
            team_forms.values(),
            key=lambda item: (
                -item["ppg"],
                -item["gd"],
                -item["gf_m"],
                (0, int(item["team_id"])) if item["team_id"].isdigit() else (1, item["team_id"]),
            ),
        )
        ranks = {
            item["team_id"]: (rank, _tier(rank, len(ordered)))
            for rank, item in enumerate(ordered, start=1)
        }
        home_id = _norm(fixture.get("provider_home_id"))
        away_id = _norm(fixture.get("provider_away_id"))
        mean_last5_gf_m = sum(item["gf_m"] for item in team_forms.values()) / len(team_forms)
        home_form = team_forms[home_id]
        away_form = team_forms[away_id]
        results.append({
            "Fixture ID": fid,
            "League Season ID": season_id,
            "Provider League ID": league_id,
            "League": _norm(fixture.get("league_code")),
            "Fixture": _norm(fixture.get("home_team")) + " v " + _norm(fixture.get("away_team")),
            "Kickoff UTC": kickoff.isoformat(),
            "League Recent Avg Goals (Team-Form)": round(mean_last5_gf_m, 6),
            "League Form Sample (Teams)": valid_n,
            "League Roster Size": len(team_ids),
            "Home Form Rank (League)": ranks[home_id][0],
            "Home Form Tier": ranks[home_id][1],
            "Away Form Rank (League)": ranks[away_id][0],
            "Away Form Tier": ranks[away_id][1],
            "Status": "VERIFIED_FULL_PROVIDER_COHORT_LAST5",
            "Reason": "",
            "Roster Snapshot ID": roster_snapshot_id,
            "Match Snapshot ID": match_snapshot_id,
            "Roster Team IDs": "|".join(sorted(team_ids)),
            "Roster Source SHA256": _norm(roster_manifest.get("source_sha256")),
            "Match Source SHA256": _norm(match_manifest.get("source_sha256")),
            "Home Last-5 Fixture IDs": "|".join(home_form["fixture_ids"]),
            "Away Last-5 Fixture IDs": "|".join(away_form["fixture_ids"]),
            "Last-5 Cutoff UTC": kickoff.isoformat(),
            "Source Retrieved UTC": max(
                _norm(roster_manifest.get("retrieved_utc")),
                _norm(match_manifest.get("retrieved_utc")),
            ),
        })
    return results
