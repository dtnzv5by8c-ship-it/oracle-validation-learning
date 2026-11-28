"""Strict final temporal admission for the rolling upcoming fixture spine."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable, Mapping


def filter_future_spine(
    rows: Iterable[Mapping[str, Any]], cutoff_utc: datetime
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split rows using one authoritative, timezone-aware UTC cutoff.

    A kickoff equal to the cutoff is excluded. Invalid or timezone-naive kickoff
    values fail closed rather than being silently admitted or dropped.
    """
    if cutoff_utc.tzinfo is None or cutoff_utc.utcoffset() is None:
        raise ValueError("FAIL-CLOSED: producer cutoff must be timezone-aware")
    cutoff = cutoff_utc.astimezone(timezone.utc)

    accepted: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for source in rows:
        row = dict(source)
        raw = row.get("kickoff_utc")
        try:
            kickoff = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"FAIL-CLOSED: invalid kickoff_utc for fixture {row.get('fixture_id')}: {raw!r}"
            ) from exc
        if kickoff.tzinfo is None or kickoff.utcoffset() is None:
            raise ValueError(
                f"FAIL-CLOSED: timezone-naive kickoff_utc for fixture {row.get('fixture_id')}"
            )
        if kickoff.astimezone(timezone.utc) > cutoff:
            accepted.append(row)
        else:
            excluded.append(row)
    return accepted, excluded
