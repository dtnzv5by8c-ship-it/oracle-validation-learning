"""Exact provider Fixture-ID candidate resolution helpers."""

IDENTITY_FIELDS = ("id","date_unix","homeID","awayID","home_name","away_name","competition_id","season")

def _v(row, key):
    value = row.get(key)
    return "" if value is None else str(value).strip()

def collapse_exact_provider_id_candidates(candidates):
    if not candidates:
        return None, "UNMATCHED_PROVIDER_FIXTURE_ID", "No current provider row carries the exact Fixture ID."
    signatures = {tuple(_v(row, field) for field in IDENTITY_FIELDS) for row in candidates}
    if len(signatures) == 1:
        return candidates[0], "MATCHED_EXACT_PROVIDER_FIXTURE_ID", "Duplicate current provider rows are identical across all identity-bearing fields."
    return None, "AMBIGUOUS_PROVIDER_FIXTURE_ID", "Multiple current provider rows share the exact Fixture ID but disagree on identity-bearing fields."