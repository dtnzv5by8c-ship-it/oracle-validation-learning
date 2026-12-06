"""Strict primary FootyStats league-table position extraction.

Only `data.league_table` is admitted for the overall competition position.
Cup-wide aggregate tables, home/away tables, and round/group-specific tables
are deliberately excluded because they do not always represent the main league.
"""
from __future__ import annotations

from typing import Any, Mapping


def extract_primary_league_table_positions(
    payload: Mapping[str, Any],
) -> tuple[dict[str, int], str]:
    """Return exact provider Team-ID → positive rank from the primary league table.

    A NULL/missing primary table is not replaced by all_matches_table_overall or
    specific_tables. Duplicate IDs/ranks, missing IDs, or invalid positions fail
    closed for the entire table rather than returning a partial ranking.
    """
    if payload.get("success") is not True:
        return {}, "PROVIDER_SUCCESS_FALSE"
    data = payload.get("data")
    if not isinstance(data, Mapping):
        return {}, "PRIMARY_LEAGUE_TABLE_DATA_MISSING"
    table = data.get("league_table")
    if table is None:
        return {}, "PRIMARY_LEAGUE_TABLE_NULL_CUP_OR_MULTI_STAGE"
    if not isinstance(table, list) or not table:
        return {}, "PRIMARY_LEAGUE_TABLE_EMPTY_OR_INVALID"
    positions: dict[str, int] = {}
    seen_positions: set[int] = set()
    for row in table:
        if not isinstance(row, Mapping):
            return {}, "PRIMARY_LEAGUE_TABLE_ROW_INVALID"
        team_id = str(row.get("id") or "").strip()
        raw_position = row.get("position")
        if not team_id or raw_position in (None, ""):
            return {}, "PRIMARY_LEAGUE_TABLE_TEAM_ID_OR_POSITION_MISSING"
        try:
            numeric_position = float(raw_position)
        except (TypeError, ValueError):
            return {}, "PRIMARY_LEAGUE_TABLE_POSITION_NOT_NUMERIC"
        if numeric_position <= 0 or not numeric_position.is_integer():
            return {}, "PRIMARY_LEAGUE_TABLE_POSITION_NOT_POSITIVE_INTEGER"
        position = int(numeric_position)
        if team_id in positions:
            return {}, "PRIMARY_LEAGUE_TABLE_DUPLICATE_TEAM_ID"
        if position in seen_positions:
            return {}, "PRIMARY_LEAGUE_TABLE_DUPLICATE_POSITION"
        positions[team_id] = position
        seen_positions.add(position)
    return positions, "VERIFIED_PRIMARY_LEAGUE_TABLE"
