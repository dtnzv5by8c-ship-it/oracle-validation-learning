"""Deterministic, point-in-time team form summaries for Master OMI."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable, Mapping, Any


UNAVAILABLE = "UNAVAILABLE_INSUFFICIENT_SAMPLE"


def summarize_team_history(
    records: Iterable[Mapping[str, Any]],
    *,
    limit: int,
    kickoff_unix: float,
) -> dict[str, Any]:
    """Summarise one team's completed matches strictly before a target kickoff.

    Each record must contain timestamp, goals_for, goals_against, result and
    fixture_id. The returned W/D/L sequence and fixture-ID list are oldest to
    newest, with the final item being the most recent qualifying match.
    """
    if limit <= 0:
        raise ValueError("limit must be positive")

    eligible = []
    for row in records:
        # Score values are not enough to prove a match was completed. Admit only
        # provider-confirmed full-time results to pre-match form calculations.
        status=str(row.get("status") or "").strip().lower()
        if status not in {"complete","completed","finished","full-time","fulltime","ft"}:
            continue
        timestamp = float(row["timestamp"])
        if timestamp >= float(kickoff_unix):
            continue
        eligible.append({
            "timestamp": timestamp,
            "goals_for": float(row["goals_for"]),
            "goals_against": float(row["goals_against"]),
            "result": str(row["result"]).upper(),
            "fixture_id": str(row["fixture_id"]),
        })

    eligible.sort(key=lambda x: (x["timestamp"], x["fixture_id"]), reverse=True)
    selected = eligible[:limit]
    sample = len(selected)
    source_order = list(reversed(selected))
    ids = [x["fixture_id"] for x in source_order]
    cutoff = (
        datetime.fromtimestamp(selected[0]["timestamp"], tz=timezone.utc).isoformat()
        if selected else ""
    )

    base = {
        "sample": sample,
        "cutoff": cutoff,
        "source_fixture_ids": "|".join(ids),
        "form": UNAVAILABLE,
        "points": UNAVAILABLE,
        "ppg": UNAVAILABLE,
        "gf_m": UNAVAILABLE,
        "ga_m": UNAVAILABLE,
        "btts": UNAVAILABLE,
        "fts": UNAVAILABLE,
        "cs": UNAVAILABLE,
        "complete": False,
    }
    if sample < limit:
        return base

    points_by_result = {"W": 3, "D": 1, "L": 0}
    if any(x["result"] not in points_by_result for x in source_order):
        return base

    points = sum(points_by_result[x["result"]] for x in source_order)
    goals_for = sum(x["goals_for"] for x in source_order)
    goals_against = sum(x["goals_against"] for x in source_order)
    count = len(source_order)

    base.update({
        "form": " ".join(x["result"] for x in source_order),
        "points": points,
        "ppg": points / count,
        "gf_m": goals_for / count,
        "ga_m": goals_against / count,
        "btts": sum(x["goals_for"] > 0 and x["goals_against"] > 0 for x in source_order) / count,
        "fts": sum(x["goals_for"] == 0 for x in source_order) / count,
        "cs": sum(x["goals_against"] == 0 for x in source_order) / count,
        "complete": True,
    })
    return base
