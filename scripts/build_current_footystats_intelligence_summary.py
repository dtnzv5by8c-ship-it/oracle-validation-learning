#!/usr/bin/env python3
"""Build the current-generation FootyStats audit summary from persisted data only.

No API calls are made. The output is bound to the exact current spine bytes,
Fixture-ID set, report period and source metadata. Values are independently
classified using the provider Team IDs and strict pre-kickoff timestamps.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPINE = ROOT / "data/fixtures/governed_50league_current.csv"
MANIFEST = ROOT / "data/fixtures/governed_50league_current_manifest.json"
MI = ROOT / "oracle_upcoming_50/footystats_market_intelligence.csv"
OUT = ROOT / "recovery/fixtures/current/intelligence"
OUT.mkdir(parents=True, exist_ok=True)

SOURCE_METRICS = [
    ("PPG","PPG","ppg","matches_played"),
    ("PPG Home","PPG_HOME","ppg_home","matches_played_home"),
    ("PPG Away","PPG_AWAY","ppg_away","matches_played_away"),
    ("GF/M","GF_PER_MATCH","gf_m","matches_played"),
    ("GA/M","GA_PER_MATCH","ga_m","matches_played"),
    ("GF/M Home","GF_M_HOME","gf_m_home","matches_played_home"),
    ("GF/M Away","GF_M_AWAY","gf_m_away","matches_played_away"),
    ("GA/M Home","GA_M_HOME","ga_m_home","matches_played_home"),
    ("GA/M Away","GA_M_AWAY","ga_m_away","matches_played_away"),
    ("Average Goals","AVERAGE_GOALS","avg_goals","matches_played"),
    ("BTTS %","BTTS_PCT","btts_pct","matches_played"),
    ("Team Over 1.5 %","TEAM_OVER15_PCT","team_over15_pct","matches_played"),
    ("Team Over 1.5 % Home","TEAM_OVER15_PCT_HOME","team_over15_pct_home","matches_played_home"),
    ("Team Over 1.5 % Away","TEAM_OVER15_PCT_AWAY","team_over15_pct_away","matches_played_away"),
    ("Over 0.5 %","OVER05_PCT","over05_pct","matches_played"),
    ("Over 1.5 %","OVER15_PCT","over15_pct","matches_played"),
    ("Over 2.5 %","OVER25_PCT","over25_pct","matches_played"),
    ("Over 3.5 %","OVER35_PCT","over35_pct","matches_played"),
    ("Over 4.5 %","OVER45_PCT","over45_pct","matches_played"),
    ("Under 0.5 %","UNDER05_PCT","under05_pct","matches_played"),
    ("Under 1.5 %","UNDER15_PCT","under15_pct","matches_played"),
    ("Under 2.5 %","UNDER25_PCT","under25_pct","matches_played"),
    ("Under 3.5 %","UNDER35_PCT","under35_pct","matches_played"),
    ("Under 4.5 %","UNDER45_PCT","under45_pct","matches_played"),
    ("Clean Sheet %","CS_PCT","cs_pct","matches_played"),
    ("Failed To Score %","FTS_PCT","fts_pct","matches_played"),
    ("Win %","WIN_PCT","win_pct","matches_played"),
    ("Draw %","DRAW_PCT","draw_pct","matches_played"),
    ("Loss %","LOSS_PCT","loss_pct","matches_played"),
    ("xG For AVG","XG_FOR_AVG","xg_for_avg","matches_played"),
    ("xG For AVG Home","XG_FOR_AVG_HOME","xg_for_avg_home","matches_played_home"),
    ("xG For AVG Away","XG_FOR_AVG_AWAY","xg_for_avg_away","matches_played_away"),
    ("xG Against AVG","XG_AGAINST_AVG","xg_against_avg","matches_played"),
    ("xG Against AVG Home","XG_AGAINST_AVG_HOME","xg_against_avg_home","matches_played_home"),
    ("xG Against AVG Away","XG_AGAINST_AVG_AWAY","xg_against_avg_away","matches_played_away"),
    ("Matches Played","MATCHES_PLAYED","matches_played",None),
    ("Matches Played Home","MATCHES_PLAYED_HOME","matches_played_home",None),
    ("Matches Played Away","MATCHES_PLAYED_AWAY","matches_played_away",None),
    ("League Position","TABLE_POSITION","table_position",None),
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def norm(value) -> str:
    return str(value if value is not None else "").strip()


def utc(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return None
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def main() -> None:
    for path in (SPINE, MANIFEST, MI):
        if not path.is_file() or path.stat().st_size == 0:
            raise SystemExit(f"FAIL-CLOSED: required current source missing: {path}")

    spine = read_rows(SPINE)
    intelligence = read_rows(MI)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    ids = [norm(row.get("fixture_id")) for row in spine]
    mi_ids = [norm(row.get("fixture_id")) for row in intelligence]
    if not ids or any(not fid for fid in ids) or len(ids) != len(set(ids)):
        raise SystemExit("FAIL-CLOSED: spine Fixture IDs are blank, duplicate or empty")
    if len(mi_ids) != len(set(mi_ids)) or set(mi_ids) != set(ids) or len(mi_ids) != len(ids):
        raise SystemExit("FAIL-CLOSED: FootyStats MI Fixture-ID set differs from current spine")
    if int(manifest.get("governed_leagues") or 0) != 50:
        raise SystemExit("FAIL-CLOSED: current source is not the governed 50-league universe")
    if int(manifest.get("fixture_rows") or 0) != len(spine):
        raise SystemExit("FAIL-CLOSED: producer manifest/spine row count mismatch")
    if not manifest.get("report_period_id") or not manifest.get("generated_utc"):
        raise SystemExit("FAIL-CLOSED: locked period or generation timestamp missing")

    spine_sha = hashlib.sha256(SPINE.read_bytes()).hexdigest()
    id_sha = hashlib.sha256("\n".join(sorted(ids)).encode()).hexdigest()
    mi_by_id = {norm(row["fixture_id"]): row for row in intelligence}
    evidence = []
    fixture_audit = []
    identity_mismatches = []
    chronology_failures = []

    for fixture in spine:
        fid = norm(fixture["fixture_id"])
        row = mi_by_id[fid]
        for key in ("home_team","away_team","league_season_id","provider_home_id","provider_away_id","date","kickoff_utc"):
            if norm(row.get(key)) != norm(fixture.get(key)):
                identity_mismatches.append({"fixture_id": fid, "field": key})
        kickoff = utc(fixture.get("kickoff_utc"))
        snap = utc(row.get("footystats_snapshot_utc"))
        max_time = utc(row.get("footystats_max_time_utc"))
        history_retrieved = utc(row.get("footystats_matches_retrieved_utc"))
        if kickoff is None or snap is None or max_time is None or history_retrieved is None or snap >= kickoff or max_time >= kickoff or history_retrieved >= kickoff:
            chronology_failures.append({"fixture_id": fid, "reason": "fixture-level source cutoff or retrieval is missing/not pre-kickoff"})

        for side in ("HOME", "AWAY"):
            prefix = "home_" if side == "HOME" else "away_"
            expected_id = norm(fixture.get("provider_home_id" if side == "HOME" else "provider_away_id"))
            expected_name = norm(fixture.get("home_team" if side == "HOME" else "away_team"))
            for label, code, suffix, denominator_suffix in SOURCE_METRICS:
                field = f"fs_{prefix}{suffix}"
                value = norm(row.get(field))
                status = norm(row.get(field + "_status"))
                source_key = norm(row.get(field + "_source_key"))
                source_time = norm(row.get(field + "_snapshot_cutoff_utc"))
                retrieved_time = norm(row.get(field + "_snapshot_retrieved_utc"))
                team_id = norm(row.get(field + "_provider_team_id"))
                team_name = norm(row.get(field + "_provider_team_name"))
                missing_reason = norm(row.get(field + "_missingness_reason"))
                source_cutoff = utc(source_time)
                source_retrieved = utc(retrieved_time)
                expected_identity = team_id == expected_id
                provider_name_match = team_name == expected_name

                if not expected_identity:
                    metric_status = "UNVERIFIED"
                    reason = "PROVIDER_TEAM_ID_MISMATCH"
                    identity_mismatches.append({
                        "fixture_id": fid, "side": side, "metric": code,
                        "expected_team_id": expected_id, "actual_team_id": team_id
                    })
                elif source_cutoff is None or source_retrieved is None or kickoff is None or source_cutoff >= kickoff or source_retrieved >= kickoff:
                    metric_status = "UNVERIFIED"
                    reason = "SOURCE_CUTOFF_OR_RETRIEVAL_ORDER_OR_PIT_INVALID"
                    chronology_failures.append({
                        "fixture_id": fid, "side": side, "metric": code,
                        "source_cutoff": source_time, "source_retrieved": retrieved_time,
                        "kickoff": fixture.get("kickoff_utc")
                    })
                elif status == "DIRECT_PROVIDER" and value not in ("", "UNAVAILABLE") and source_key:
                    metric_status = "FOOTYSTATS_DIRECT"
                    reason = ""
                elif status in ("PROVIDER_STAT_FIELD_CONFLICT", "PROVIDER_TEAM_ID_NOT_IN_SNAPSHOT"):
                    metric_status = "UNVERIFIED"
                    reason = missing_reason or status
                elif status == "PROVIDER_FIELD_MISSING" and value in ("", "UNAVAILABLE"):
                    metric_status = "UNAVAILABLE"
                    reason = missing_reason or "PROVIDER_FIELD_MISSING"
                else:
                    metric_status = "UNVERIFIED"
                    reason = "UNRECOGNISED_SOURCE_STATUS_OR_MISSING_SOURCE_KEY"

                denominator = "UNAVAILABLE"
                if denominator_suffix:
                    denominator = norm(row.get(f"fs_{prefix}{denominator_suffix}"))
                if metric_status == "FOOTYSTATS_DIRECT" and denominator_suffix and denominator in ("", "UNAVAILABLE"):
                    metric_status = "FOOTYSTATS_DIRECT_DENOMINATOR_UNAVAILABLE"
                    reason = "DIRECT_PROVIDER_VALUE_WITHOUT_DIRECT_MATCH_COUNT"

                evidence.append({
                    "Fixture ID": fid, "date": fixture.get("date"),
                    "league": fixture.get("league_code") or "",
                    "home_team": fixture.get("home_team"), "away_team": fixture.get("away_team"),
                    "provider": "FootyStats", "provider_fixture_id": fid,
                    "provider_home_id": fixture.get("provider_home_id"),
                    "provider_away_id": fixture.get("provider_away_id"),
                    "provider_season": fixture.get("league_season_id"),
                    "provider_league": fixture.get("league_code") or "",
                    "side": "Home" if side == "HOME" else "Away",
                    "team_provider_id": team_id, "team_provider_name": team_name,
                    "metric": label, "metric_code": code,
                    "value": value if value not in ("", "UNAVAILABLE") else "UNAVAILABLE",
                    "denominator_sample": denominator,
                    "source_timestamp": source_time, "source_timestamp_utc": source_time,
                    "provider_max_time_cutoff_utc": source_time,
                    "provider_retrieved_utc": retrieved_time,
                    "kickoff_utc": fixture.get("kickoff_utc"),
                    "pre_match_status": "VERIFIED_PRE_KICKOFF" if source_cutoff and source_retrieved and kickoff and source_cutoff < kickoff and source_retrieved < kickoff else "UNVERIFIED",
                    "freshness": "PREMATCH_SNAPSHOT" if source_cutoff and source_retrieved and kickoff and source_cutoff < kickoff and source_retrieved < kickoff else "UNVERIFIED",
                    "provenance": "Persisted same-generation FootyStats producer MI snapshot",
                    "source_quality": "DIRECT_PROVIDER_VALUE" if metric_status.startswith("FOOTYSTATS_DIRECT") else metric_status,
                    "substitution_flag": "FALSE", "missingness_reason": reason,
                    "source_key": source_key, "status": metric_status,
                    "provider_team_name_match": provider_name_match,
                    "report_period_id": manifest.get("report_period_id"),
                    "source_generated_utc": manifest.get("generated_utc"),
                    "rolling_spine_sha256": spine_sha, "fixture_id_set_sha256": id_sha
                })

        fixture_audit.append({
            "fixture_id": fid, "home_team": fixture.get("home_team"), "away_team": fixture.get("away_team"),
            "provider_home_id": fixture.get("provider_home_id"), "provider_away_id": fixture.get("provider_away_id"),
            "identity_status": "EXACT_PROVIDER_FIXTURE_ID",
            "intelligence_status": "DIRECT_PROVIDER_SNAPSHOT" if snap and max_time and kickoff and snap < kickoff and max_time < kickoff else "UNVERIFIED",
            "report_period_id": manifest.get("report_period_id"),
            "source_generated_utc": manifest.get("generated_utc"),
            "rolling_spine_sha256": spine_sha, "fixture_id_set_sha256": id_sha
        })

    if identity_mismatches:
        raise SystemExit("FAIL-CLOSED: current FootyStats fixture/team identity mismatch: " + json.dumps(identity_mismatches[:10]))
    if chronology_failures:
        raise SystemExit("FAIL-CLOSED: current FootyStats snapshot is not strictly pre-kickoff: " + json.dumps(chronology_failures[:10]))

    evidence_path = OUT / "footystats_current_fixture_intelligence.csv"
    fixture_audit_path = OUT / "fixture_intelligence_audit.csv"
    summary_path = OUT / "footystats_current_fixture_intelligence_summary.json"
    with evidence_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(evidence[0].keys()) if evidence else ["Fixture ID","status"])
        writer.writeheader()
        writer.writerows(evidence)
    with fixture_audit_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(fixture_audit[0].keys()) if fixture_audit else ["fixture_id","identity_status"])
        writer.writeheader()
        writer.writerows(fixture_audit)

    direct = sum(row["status"] == "FOOTYSTATS_DIRECT" for row in evidence)
    unavailable = sum(row["status"] == "UNAVAILABLE" for row in evidence)
    denominator_unavailable = sum(row["status"] == "FOOTYSTATS_DIRECT_DENOMINATOR_UNAVAILABLE" for row in evidence)
    unverified = sum(row["status"] == "UNVERIFIED" for row in evidence)
    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_generated_utc": manifest.get("generated_utc"),
        "rolling_spine_sha256": spine_sha, "fixture_id_set_sha256": id_sha,
        "report_period_id": manifest.get("report_period_id"),
        "window_start": manifest.get("window_start"), "window_end": manifest.get("window_end"),
        "governed_fixture_rows": len(spine), "unique_provider_fixture_ids": len(set(ids)),
        "governed_leagues": int(manifest.get("governed_leagues") or 0),
        "season_ids_with_fixtures": int(manifest.get("season_ids_with_fixtures") or 0),
        "exact_fixture_rows": len(fixture_audit), "ambiguous_fixture_rows": 0, "unmatched_fixture_rows": 0,
        "intelligence_rows": len(evidence), "direct_provider_value_rows": direct,
        "unavailable_value_rows": unavailable, "denominator_unavailable_rows": denominator_unavailable,
        "unverified_value_rows": unverified, "metrics_requested": len(SOURCE_METRICS),
        "private_repository_used": False, "historical_season_fallback_used": False,
        "fuzzy_matching_used": False, "oracle_v1_6_changed": False, "master_omi_a_et_changed": False,
        "governance": "Offline audit of the exact persisted FootyStats producer snapshot; no additional provider API calls."
    }
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    expected_rows = len(spine) * 2 * len(SOURCE_METRICS)
    if len(evidence) != expected_rows or len(fixture_audit) != len(spine):
        raise SystemExit("FAIL-CLOSED: FootyStats evidence row count does not match 2 teams x 39 metrics x fixtures")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
