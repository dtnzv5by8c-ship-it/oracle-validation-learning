"""Safe flattening and extraction of FootyStats team-season stat payloads."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from typing import Any

_EMPTY = (None, "", "null", "UNAVAILABLE")


def is_empty(value: Any) -> bool:
    return value in _EMPTY


def _stat_blocks(stats: Any) -> list[Mapping[str, Any]]:
    if isinstance(stats, Mapping):
        return [stats]
    if isinstance(stats, list):
        return [item for item in stats if isinstance(item, Mapping)]
    return []


def flatten_team_stats(team: Mapping[str, Any] | None) -> tuple[dict[str, Any], dict[str, list[Any]]]:
    """Merge all stats blocks without silently choosing between conflicting values.

    Team identity, names, and top-level fields are retained. Complementary keys from
    every dictionary in the stats array are merged. If a key appears with different
    non-empty values in multiple blocks, it is quarantined rather than promoted.
    """
    if not isinstance(team, Mapping):
        return {}, {}

    flat = {str(k): v for k, v in team.items() if k != "stats"}
    candidates: dict[str, list[Any]] = defaultdict(list)

    for block in _stat_blocks(team.get("stats")):
        # Support named-stat wrappers as well as ordinary key/value stat dictionaries.
        name = block.get("name") or block.get("key") or block.get("field") or block.get("metric")
        value_key = next((k for k in ("value", "val", "stat_value") if k in block), None)
        if name and value_key is not None and not is_empty(block.get(value_key)):
            candidates[str(name)].append(block[value_key])

        nested = block.get("stats")
        items = nested.items() if isinstance(nested, Mapping) else block.items()
        for key, value in items:
            if key in {"name", "key", "field", "metric", "value", "val", "stat_value", "stats"}:
                continue
            if not is_empty(value):
                candidates[str(key)].append(value)

    conflicts: dict[str, list[Any]] = {}
    for key, values in candidates.items():
        # A non-empty top-level field is authoritative for that field.
        if key in flat and not is_empty(flat[key]):
            continue
        distinct: dict[str, Any] = {str(value): value for value in values}
        if len(distinct) == 1:
            flat[key] = next(iter(distinct.values()))
        elif len(distinct) > 1:
            conflicts[key] = list(distinct.values())

    return flat, conflicts


def get_team_stat(
    team: Mapping[str, Any] | None, *keys: str
) -> tuple[Any | None, str, str | None]:
    """Return value, status, and selected source key; duplicate conflicts fail closed."""
    flat, conflicts = flatten_team_stats(team)
    for key in keys:
        if key in flat and not is_empty(flat[key]):
            return flat[key], "DIRECT", key
        if key in conflicts:
            return None, "CONFLICT", key
    return None, "MISSING", None


def get_team_position(
    team: Mapping[str, Any] | None,
) -> tuple[int | None, str, str | None]:
    """Select an exact positive table position across documented/legacy aliases.

    A zero in the top-level `table_position` field is commonly an unavailable
    placeholder. Do not stop at that sentinel if `leaguePosition_overall`
    contains a valid direct value. If two valid positive aliases disagree, fail
    closed rather than choosing one.
    """
    valid: dict[int, str] = {}
    invalid_seen = False
    conflict_seen: str | None = None
    for key in ("table_position", "leaguePosition_overall"):
        raw, status, source_key = get_team_stat(team, key)
        if status == "CONFLICT":
            conflict_seen = key
            continue
        if status != "DIRECT":
            continue
        try:
            number = float(raw)
        except (TypeError, ValueError):
            invalid_seen = True
            continue
        if not number.is_integer() or number <= 0:
            invalid_seen = True
            continue
        valid[int(number)] = source_key or key
    if conflict_seen:
        return None, "CONFLICT", conflict_seen
    if len(valid) > 1:
        return None, "CONFLICT", "TABLE_POSITION_ALIASES_DISAGREE"
    if len(valid) == 1:
        number, key = next(iter(valid.items()))
        return number, "DIRECT", key
    return (None, "INVALID", "table_position") if invalid_seen else (None, "MISSING", None)
