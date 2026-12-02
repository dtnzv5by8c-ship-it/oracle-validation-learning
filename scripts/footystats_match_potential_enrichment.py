#!/usr/bin/env python3
"""Enrich the current governed FootyStats MI CSV with four match-level potentials.

The request is made once per exact provider Fixture ID. Values are admitted only
when the Match Details response identifies the exact fixture, home/away provider
IDs and season, is still incomplete, has a home/away distinction, and the response
was received strictly before kickoff. Missing values remain explicit.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SPINE = ROOT / "data/fixtures/governed_50league_current.csv"
MANIFEST = ROOT / "data/fixtures/governed_50league_current_manifest.json"
MI = ROOT / "oracle_upcoming_50/footystats_market_intelligence.csv"
OUT = ROOT / "recovery/fixtures/current/intelligence/footystats_match_potential_enrichment_summary.json"
API_BASE = "https://api.football-data-api.com/match"
POTENTIAL_FIELDS = {
    "fs_btts_potential": "btts_potential",
    "fs_o15_potential": "o15_potential",
    "fs_o25_potential": "o25_potential",
    "fs_u45_potential": "u45_potential",
}
METADATA_FIELDS = [
    "fs_match_potential_match_id",
    "fs_match_potential_home_id",
    "fs_match_potential_away_id",
    "fs_match_potential_season_id",
    "fs_match_potential_kickoff_utc",
    "fs_match_potential_retrieved_utc",
    "fs_match_potential_status",
    "fs_match_potential_provider_match_status",
    "fs_match_potential_provider_no_home_away",
    "fs_match_potential_spine_sha256",
    "fs_match_potential_fixture_id_set_sha256",
    "fs_match_potential_report_period_id",
    "fs_match_potential_endpoint",
]
FIELDNAMES = (
    list(POTENTIAL_FIELDS)
    + [key + "_status" for key in POTENTIAL_FIELDS]
    + [key + "_source_key" for key in POTENTIAL_FIELDS]
    + METADATA_FIELDS
)


def norm(value):
    return str(value if value is not None else "").strip()


def parse_utc(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return None
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_rows(path: Path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def response_object(payload):
    if payload.get("success") is not True:
        raise RuntimeError("FOOTYSTATS_MATCH_DETAILS_SUCCESS_FALSE")
    data = payload.get("data")
    if isinstance(data, list):
        if len(data) != 1:
            raise RuntimeError("FOOTYSTATS_MATCH_DETAILS_DATA_NOT_SINGLE_MATCH")
        data = data[0]
    if not isinstance(data, dict):
        raise RuntimeError("FOOTYSTATS_MATCH_DETAILS_DATA_MISSING")
    return data


def fetch_match_details(api_key: str, fixture_id: str):
    url = API_BASE + "?" + urlencode({"key": api_key, "match_id": fixture_id})
    request = Request(url, headers={"User-Agent": "Project-Oracle-Master-OMI/1.0"})
    last_error = None
    for attempt in range(4):
        try:
            with urlopen(request, timeout=60) as response:
                payload = json.loads(response.read().decode("utf-8"))
                received = datetime.now(timezone.utc)
                return response_object(payload), received, int(getattr(response, "status", 200))
        except HTTPError as exc:
            if exc.code in (401, 403):
                raise SystemExit(
                    f"FAIL-CLOSED: FootyStats API authentication/permission failure HTTP {exc.code}"
                )
            last_error = f"HTTP_{exc.code}"
            if exc.code == 429 or 500 <= exc.code < 600:
                if attempt < 3:
                    retry_after = None
                    try:
                        retry_after = float(exc.headers.get("Retry-After"))
                    except (TypeError, ValueError):
                        pass
                    delay = retry_after if retry_after is not None else min(300, 30 * (2 ** attempt))
                    print(
                        f"FootyStats Match Details retry {attempt + 1}/3 for Fixture ID {fixture_id} "
                        f"after {delay:.0f}s ({last_error})",
                        flush=True,
                    )
                    time.sleep(max(1, delay))
                    continue
            break
        except (URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            last_error = type(exc).__name__ + ":" + str(exc)[:200]
            if attempt < 3:
                delay = min(60, 5 * (2 ** attempt))
                print(
                    f"FootyStats Match Details retry {attempt + 1}/3 for Fixture ID {fixture_id} "
                    f"after {delay}s ({type(exc).__name__})",
                    flush=True,
                )
                time.sleep(delay)
                continue
            break
    raise RuntimeError(last_error or "FOOTYSTATS_MATCH_DETAILS_REQUEST_FAILED")


def same_generation_reusable(row, fixture, spine_sha, fixture_set_sha, period_id):
    kickoff = parse_utc(fixture.get("kickoff_utc"))
    retrieved = parse_utc(row.get("fs_match_potential_retrieved_utc"))
    try:
        no_home_away = int(float(row.get("fs_match_potential_provider_no_home_away")))
    except (TypeError, ValueError):
        return False
    if not (
        norm(row.get("fs_match_potential_match_id")) == norm(fixture.get("fixture_id"))
        and norm(row.get("fs_match_potential_home_id")) == norm(fixture.get("provider_home_id"))
        and norm(row.get("fs_match_potential_away_id")) == norm(fixture.get("provider_away_id"))
        and norm(row.get("fs_match_potential_season_id")) == norm(fixture.get("league_season_id"))
        and norm(row.get("fs_match_potential_kickoff_utc")) == norm(fixture.get("kickoff_utc"))
        and norm(row.get("fs_match_potential_spine_sha256")) == spine_sha
        and norm(row.get("fs_match_potential_fixture_id_set_sha256")) == fixture_set_sha
        and norm(row.get("fs_match_potential_report_period_id")) == period_id
        and norm(row.get("fs_match_potential_status")) == "VERIFIED_PRE_KICKOFF"
        and norm(row.get("fs_match_potential_provider_match_status")).lower() == "incomplete"
        and no_home_away == 0
        and kickoff is not None and retrieved is not None and retrieved < kickoff
    ):
        return False
    for field in POTENTIAL_FIELDS:
        status = norm(row.get(field + "_status"))
        if status not in {"DIRECT_PROVIDER", "PROVIDER_FIELD_MISSING"}:
            return False
        raw = norm(row.get(field))
        if status == "DIRECT_PROVIDER":
            try:
                value = float(raw)
            except (TypeError, ValueError):
                return False
            if not 0 <= value <= 100:
                return False
    return True


def classify_match_response(fixture, data, received, http_status, spine_sha, fixture_set_sha, period_id):
    fixture_id = norm(fixture.get("fixture_id"))
    try:
        expected_kickoff_unix = int(parse_utc(fixture.get("kickoff_utc")).timestamp())
        actual_kickoff_unix = int(float(data.get("date_unix")))
        no_home_away = int(float(data.get("no_home_away", 1)))
    except (AttributeError, TypeError, ValueError, OverflowError):
        raise RuntimeError("FOOTYSTATS_MATCH_DETAILS_IDENTITY_OR_KICKOFF_MISSING")
    identity = (
        norm(data.get("id")) == fixture_id
        and norm(data.get("homeID")) == norm(fixture.get("provider_home_id"))
        and norm(data.get("awayID")) == norm(fixture.get("provider_away_id"))
        and norm(data.get("competition_id")) == norm(fixture.get("league_season_id"))
        and actual_kickoff_unix == expected_kickoff_unix
    )
    if not identity:
        raise SystemExit(
            "FAIL-CLOSED: FootyStats Match Details exact ID/team/season/kickoff mismatch for Fixture ID "
            + fixture_id
        )

    kickoff = parse_utc(fixture.get("kickoff_utc"))
    if kickoff is None or received >= kickoff:
        raise RuntimeError("MATCH_DETAILS_CAPTURE_NOT_STRICTLY_PRE_KICKOFF")

    status = norm(data.get("status")).lower()
    if status != "incomplete" or no_home_away != 0:
        raise RuntimeError("PROVIDER_MATCH_NOT_UPCOMING_HOME_AWAY_FIXTURE")

    output = {
        "fs_match_potential_match_id": fixture_id,
        "fs_match_potential_home_id": norm(data.get("homeID")),
        "fs_match_potential_away_id": norm(data.get("awayID")),
        "fs_match_potential_season_id": norm(data.get("competition_id")),
        "fs_match_potential_kickoff_utc": norm(fixture.get("kickoff_utc")),
        "fs_match_potential_retrieved_utc": received.isoformat(),
        "fs_match_potential_status": "VERIFIED_PRE_KICKOFF",
        "fs_match_potential_provider_match_status": status,
        "fs_match_potential_provider_no_home_away": no_home_away,
        "fs_match_potential_spine_sha256": spine_sha,
        "fs_match_potential_fixture_id_set_sha256": fixture_set_sha,
        "fs_match_potential_report_period_id": period_id,
        "fs_match_potential_endpoint": "GET /match?match_id=<exact_fixture_id>",
    }
    direct = 0
    unavailable = 0
    for target, provider_key in POTENTIAL_FIELDS.items():
        raw = data.get(provider_key)
        try:
            number = float(raw) if raw is not None and str(raw).strip() != "" else None
        except (TypeError, ValueError):
            number = None
        if number is not None and 0 <= number <= 100:
            output[target] = number
            output[target + "_status"] = "DIRECT_PROVIDER"
            output[target + "_source_key"] = provider_key
            direct += 1
        else:
            output[target] = "UNAVAILABLE: PROVIDER_FIELD_MISSING_OR_INVALID"
            output[target + "_status"] = "PROVIDER_FIELD_MISSING"
            output[target + "_source_key"] = provider_key
            unavailable += 1
    return output, direct, unavailable, http_status


def main():
    api_key = norm(os.environ.get("FOOTYSTATS_API_KEY"))
    if not api_key:
        raise SystemExit("FAIL-CLOSED: FOOTYSTATS_API_KEY is not configured")
    for path in (SPINE, MANIFEST, MI):
        if not path.is_file() or path.stat().st_size == 0:
            raise SystemExit(f"FAIL-CLOSED: required current source missing: {path}")

    spine = load_rows(SPINE)
    intelligence = load_rows(MI)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if int(manifest.get("governed_leagues") or 0) != 50:
        raise SystemExit("FAIL-CLOSED: report universe is not 50 leagues")
    if int(manifest.get("fixture_rows") or 0) != len(spine) or len(spine) == 0:
        raise SystemExit("FAIL-CLOSED: manifest/spine row-count mismatch")
    if len(intelligence) != len(spine):
        raise SystemExit("FAIL-CLOSED: current FootyStats MI row count differs from spine")

    spine_ids = [norm(row.get("fixture_id")) for row in spine]
    intelligence_ids = [norm(row.get("fixture_id")) for row in intelligence]
    if (
        any(not value for value in spine_ids)
        or len(spine_ids) != len(set(spine_ids))
        or len(intelligence_ids) != len(set(intelligence_ids))
        or set(spine_ids) != set(intelligence_ids)
    ):
        raise SystemExit("FAIL-CLOSED: exact current Fixture-ID parity failed")

    spine_sha = sha256(SPINE)
    fixture_set_sha = hashlib.sha256("\n".join(sorted(spine_ids)).encode()).hexdigest()
    period_id = norm(manifest.get("report_period_id"))
    if not period_id:
        raise SystemExit("FAIL-CLOSED: report period ID missing")

    old_by_id = {norm(row["fixture_id"]): row for row in intelligence}
    fixture_by_id = {norm(row["fixture_id"]): row for row in spine}
    fields = list(intelligence[0].keys())
    for field in FIELDNAMES:
        if field not in fields:
            fields.append(field)

    total_calls = 0
    reused = 0
    api_errors = 0
    direct_by_field = {field: 0 for field in POTENTIAL_FIELDS}
    missing_by_field = {field: 0 for field in POTENTIAL_FIELDS}
    output_rows = []

    for index, fixture_id in enumerate(spine_ids, start=1):
        fixture = fixture_by_id[fixture_id]
        row = dict(old_by_id[fixture_id])
        if same_generation_reusable(row, fixture, spine_sha, fixture_set_sha, period_id):
            reused += 1
            for field in POTENTIAL_FIELDS:
                if norm(row.get(field + "_status")) == "DIRECT_PROVIDER":
                    direct_by_field[field] += 1
                else:
                    missing_by_field[field] += 1
        else:
            try:
                data, received, http_status = fetch_match_details(api_key, fixture_id)
                record, direct_count, missing_count, _ = classify_match_response(
                    fixture, data, received, http_status, spine_sha, fixture_set_sha, period_id
                )
                row.update(record)
                total_calls += 1
                for field in POTENTIAL_FIELDS:
                    if norm(row.get(field + "_status")) == "DIRECT_PROVIDER":
                        direct_by_field[field] += 1
                    else:
                        missing_by_field[field] += 1
            except SystemExit:
                raise
            except Exception as exc:
                api_errors += 1
                total_calls += 1
                now = datetime.now(timezone.utc).isoformat()
                row.update({
                    "fs_match_potential_match_id": fixture_id,
                    "fs_match_potential_home_id": norm(fixture.get("provider_home_id")),
                    "fs_match_potential_away_id": norm(fixture.get("provider_away_id")),
                    "fs_match_potential_season_id": norm(fixture.get("league_season_id")),
                    "fs_match_potential_kickoff_utc": norm(fixture.get("kickoff_utc")),
                    "fs_match_potential_retrieved_utc": now,
                    "fs_match_potential_status": "UNAVAILABLE",
                    "fs_match_potential_provider_match_status": "UNAVAILABLE",
                    "fs_match_potential_provider_no_home_away": "UNAVAILABLE",
                    "fs_match_potential_spine_sha256": spine_sha,
                    "fs_match_potential_fixture_id_set_sha256": fixture_set_sha,
                    "fs_match_potential_report_period_id": period_id,
                    "fs_match_potential_endpoint": "GET /match?match_id=<exact_fixture_id>",
                })
                for field, provider_key in POTENTIAL_FIELDS.items():
                    row[field] = "UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED"
                    row[field + "_status"] = "UNAVAILABLE"
                    row[field + "_source_key"] = provider_key
                    missing_by_field[field] += 1
                print(
                    f"Match potential unavailable for Fixture ID {fixture_id}: "
                    f"{type(exc).__name__}: {str(exc)[:240]}",
                    flush=True,
                )
        output_rows.append(row)
        if index % 25 == 0 or index == len(spine_ids):
            print(
                f"FootyStats match-potential coverage: {index}/{len(spine_ids)}; "
                f"API calls={total_calls}; reused={reused}; errors={api_errors}",
                flush=True,
            )
        if index < len(spine_ids) and not same_generation_reusable(
            old_by_id[fixture_id], fixture, spine_sha, fixture_set_sha, period_id
        ):
            # Keep request volume below the documented 1,800 requests/hour plan limit.
            time.sleep(2.05)

    temp_path = MI.with_suffix(".match-potential.tmp")
    with temp_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(output_rows)
    os.replace(temp_path, MI)

    generated = datetime.now(timezone.utc).isoformat()
    summary = {
        "status": "PASS" if api_errors == 0 else "PARTIAL_WITH_EXPLICIT_UNAVAILABLE",
        "generated_utc": generated,
        "report_period_id": period_id,
        "window_start": manifest.get("window_start"),
        "window_end": manifest.get("window_end"),
        "governed_leagues": 50,
        "fixtures": len(spine),
        "rolling_spine_sha256": spine_sha,
        "fixture_id_set_sha256": fixture_set_sha,
        "provider": "FootyStats",
        "endpoint": "GET https://api.football-data-api.com/match?match_id=<exact_fixture_id>",
        "provider_calls_made": total_calls,
        "same_generation_rows_reused": reused,
        "request_errors": api_errors,
        "direct_provider_values_by_field": direct_by_field,
        "explicit_unavailable_by_field": missing_by_field,
        "private_repository_used": False,
        "fuzzy_matching_used": False,
        "historical_fallback_used": False,
        "post_kickoff_values_admitted": 0,
        "production_model_logic_changed": False,
        "canonical_market_intelligence_changed": False,
        "governance": (
            "Exact Fixture ID, team IDs, season ID, kickoff timestamp, incomplete match status, "
            "home/away distinction, same-generation hashes and strict pre-kickoff retrieval are required."
        ),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)

    # Preserve explicit missingness. A request/field problem is visible to QA and
    # never replaced by team averages or a fabricated probability.
    if sum(direct_by_field.values()) + sum(missing_by_field.values()) != 4 * len(spine):
        raise SystemExit("FAIL-CLOSED: FootyStats potential coverage tally is incomplete")


if __name__ == "__main__":
    main()
