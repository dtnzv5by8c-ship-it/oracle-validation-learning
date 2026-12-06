"""Build a per-worksheet currency and fixture-cohort map for every Master OMI export.

The map is diagnostic/report metadata only. It never modifies source worksheets,
fixture IDs, formulas, or the protected canonical A:ET worksheet.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Iterable

from openpyxl.styles import Alignment, Font
from openpyxl.comments import Comment


SHEET_NAME = "Data Currency & Coverage"
ID_HEADERS = {
    "fixtureid",
    "providerfixtureid",
    "currentfixtureid",
}
DATE_HEADERS = (
    "fixturedate",
    "date",
    "kickoffutc",
    "fixturekickoffutc",
    "matchdate",
    "dateutc",
)

EXPLICIT_ROLES = {
    "Market Intelligence CURRENT": (
        "CURRENT AUTHORITATIVE INPUT",
        "Current fixture data for the exact user-supplied reporting period. Field-level source QA remains mandatory.",
    ),
    "Market Intelligence": (
        "CANONICAL / HISTORICAL REFERENCE",
        "Locked 264-column reference surface. Do not interpret its fixture rows as the current reporting cohort.",
    ),
    "OMI REBUILD": (
        "CURRENT CALCULATION MIRROR",
        "Exact Fixture-ID keyed formulas mirroring Market Intelligence CURRENT. It does not acquire missing provider data.",
    ),
    "OMI REBUILD QA": (
        "CURRENT FIELD-LEVEL QA",
        "Coverage and row-accounting diagnostics for Market Intelligence CURRENT. Read usable coverage separately from row accounting.",
    ),
    "Historical Goal Consensus QA": (
        "CURRENT RESEARCH QA",
        "Fixture-ID keyed source, sample, baseline and pre-kickoff chronology audit for empirical historical-goal consensus/spread/range. Descriptive research only; not a forecast or calibrated probability.",
    ),
    "Actuals Kickoff Reconciliation QA": (
        "CURRENT ACTUALS QA",
        "Exact Fixture-ID/team/league/date results admission and scheduled-vs-actual kickoff reconciliation. Same-UTC-date delayed actual kickoffs are audited separately; cross-date mismatches remain blocked.",
    ),
    "TFSI Research": (
        "CURRENT RESEARCH ONLY",
        "Current-cohort TFSI_V1.0 descriptive scores. Not Oracle V1.6 probabilities and not betting eligible.",
    ),
    "Research Forecast QA": (
        "CURRENT RESEARCH QA",
        "Research forecast admission diagnostics only. Never treat research-only outputs as production predictions.",
    ),
    "Report Metadata": (
        "CURRENT REPORT METADATA",
        "Reporting window, source lineage, fixture count, release and governance statements.",
    ),
    "Report Configuration": (
        "REPORT CONFIGURATION",
        "Workbook configuration/reference values. Not a fixture-level data source.",
    ),
    "LLM Data Dictionary": (
        "FIELD DEFINITIONS",
        "Field definitions and calculation notes. Where definitions conflict, escalate for approval rather than silently changing meaning.",
    ),
    "Oracle V1.6 Output": (
        "HISTORICAL / NON-CURRENT PREDICTIONS",
        "Do not use as current Oracle predictions unless exact current-generation certification is independently recorded.",
    ),
    "Actual Results": (
        "HISTORICAL ACTUALS REFERENCE",
        "Legacy settled-result history. Current-window actuals are maintained in the CURRENT sheet after exact Fixture-ID admission.",
    ),
    "Historical Actuals 13-17": (
        "HISTORICAL ACTUALS REFERENCE",
        "Historical settled-result sample; not the current reporting cohort.",
    ),
    "Goal Market Research": (
        "HISTORICAL RESEARCH ONLY",
        "Historical research snapshot. Do not join to current fixtures by date/team name or treat it as a current prediction source.",
    ),
    "Historical Goal Context": (
        "HISTORICAL CONTEXT",
        "Historical goal-context reference, not a current fixture set.",
    ),
    "H2H Intelligence": (
        "HISTORICAL MATCH EVIDENCE",
        "Historical completed-match evidence. Current H2H outputs are separately keyed to current Fixture IDs and must be pre-kickoff.",
    ),
    "Team Form Evidence": (
        "HISTORICAL FORM EVIDENCE",
        "Historical team-form evidence. Use for research only unless exact current Fixture-ID and chronology lineage is proven.",
    ),
    "Data Quality & Risk": (
        "HISTORICAL QA REFERENCE",
        "Legacy data-quality snapshot. Current QA is in OMI REBUILD QA and the current-generation field coverage outputs.",
    ),
    "Market-Implied 1X2": (
        "CURRENT MARKET REFERENCE",
        "Exact-cohort FootyStats pre-match decimal-odds reference normalised to no-vig implied 1X2 percentages. Not Oracle V1.6 probabilities and not betting eligibility.",
    ),
    "League Form Cohort QA": (
        "CURRENT POINT-IN-TIME QA",
        "Per-fixture full provider league-season roster and Last-5 PPG rank audit. Must show exact complete roster, source cutoff, source retrieval, full roster match history and deterministic tie-break provenance.",
    ),
    "Team O1.5 Derivation QA": (
        "CURRENT DERIVED-SOURCE QA",
        "Per-fixture exact Team-ID rolling two-year Team O1.5 scoreline derivation audit. Must show complete two-year history snapshot, pre-kickoff cutoff/retrieval, numerator, denominator and source match IDs.",
    ),
    "League Goal Environment QA": (
        "CURRENT POINT-IN-TIME QA",
        "Per-fixture audit for CZ. Each reference is one distinct league-season two-year goal baseline with max_time and actual retrieval strictly before the target kickoff; minimum 10 reference seasons. Descriptive category only, not a forecast.",
    ),
    "Market Data Coverage": (
        "CURRENT COVERAGE SUMMARY",
        "Refreshes from Market Intelligence CURRENT for this report. It is an aggregate summary, not a replacement for row-level QA.",
    ),
    "Field Coverage Summary": (
        "HISTORICAL COVERAGE REFERENCE",
        "Legacy coverage summary. Do not read its row counts as the current 50-league report coverage.",
    ),
    "Archive Field Coverage": (
        "HISTORICAL COVERAGE REFERENCE",
        "Archive coverage data; not the current report population.",
    ),
    "50-League Field Coverage": (
        "COVERAGE DIAGNOSTIC",
        "Use only when its fixture IDs and report-period lineage match the current manifest; otherwise historical diagnostic only.",
    ),
    "PPG Last 3": (
        "HISTORICAL PPG REFERENCE",
        "Legacy PPG sample. Current Last-3 data is sourced from the current Team State / Market Intelligence CURRENT generation.",
    ),
    "Team Strength Backtest": (
        "HISTORICAL BACKTEST",
        "Historical evaluation output, not current fixture predictions.",
    ),
    "TFSI League Backtest": (
        "HISTORICAL RESEARCH BACKTEST",
        "Historical TFSI evaluation only. Not production model evidence.",
    ),
    "TFSI Strength Bands": (
        "HISTORICAL RESEARCH SUMMARY",
        "Historical research band summary. Does not certify current fixture outcomes.",
    ),
    "Backtest Evidence": (
        "BACKTEST EVIDENCE",
        "Use as model-validation evidence only when its model version, source period and chronology are explicitly matched to the current candidate.",
    ),
}


def _norm_header(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").strip().lower())


def _as_date(value: object) -> date | None:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    raw = str(value).strip()
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).date()
    except ValueError:
        try:
            return date.fromisoformat(raw[:10])
        except ValueError:
            return None


def _find_column(headers: list[object], candidates: set[str] | tuple[str, ...]) -> int | None:
    wanted = set(candidates)
    for index, header in enumerate(headers, start=1):
        if _norm_header(header) in wanted:
            return index
    return None


def build_data_currency_map(
    workbook,
    current_fixture_ids: Iterable[object],
    report_period_id: str,
    window_start: str,
    window_end: str,
):
    """Create/update Data Currency & Coverage using exact Fixture-ID overlap."""
    current_ids = {str(value).strip() for value in current_fixture_ids if str(value).strip()}
    if not current_ids:
        raise ValueError("DATA_CURRENCY_BLOCKED_EMPTY_CURRENT_FIXTURE_ID_SET")

    if SHEET_NAME in workbook.sheetnames:
        del workbook[SHEET_NAME]
    target = workbook.create_sheet(SHEET_NAME)

    headers = [
        "Worksheet",
        "Classification",
        "Freshness / Cohort Status",
        "Data Rows",
        "Distinct Fixture IDs",
        "Current Fixture-ID Matches",
        "Current ID Overlap %",
        "Source Date Min",
        "Source Date Max",
        "Permitted Use / Interpretation",
        "Report Period ID",
    ]
    for col, heading in enumerate(headers, start=1):
        cell = target.cell(1, col, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.comment = Comment(
            {
                "Worksheet": "Name of the workbook tab being classified.",
                "Classification": "Operational role of the tab: current input, current derivative, historical reference, research or metadata.",
                "Freshness / Cohort Status": "Exact Fixture-ID set comparison with the current reporting cohort, or an explicit non-fixture status.",
                "Data Rows": "Number of rows below the header row; may include aggregate or historical records.",
                "Distinct Fixture IDs": "Number of distinct IDs found in a recognised Fixture ID column.",
                "Current Fixture-ID Matches": "Number of distinct worksheet Fixture IDs that occur in the current governed fixture set.",
                "Current ID Overlap %": "Current fixture IDs found in the sheet divided by the current cohort size. 100% is required for a full current fixture-level tab.",
                "Source Date Min": "Earliest parseable source date in a recognised date column.",
                "Source Date Max": "Latest parseable source date in a recognised date column.",
                "Permitted Use / Interpretation": "Guardrail explaining whether the sheet may be used as current data, research evidence, historical reference or metadata.",
                "Report Period ID": "The exact UTC report window represented by the current workbook.",
            }[heading],
            "Project Oracle",
        )

    for sheet in list(workbook.worksheets):
        if sheet.title == SHEET_NAME:
            continue
        max_row = max(0, sheet.max_row - 1)
        headers_row = [sheet.cell(1, col).value for col in range(1, sheet.max_column + 1)]
        id_col = _find_column(headers_row, ID_HEADERS)
        date_col = _find_column(headers_row, DATE_HEADERS)

        fixture_ids: set[str] = set()
        if id_col is not None:
            fixture_ids = {
                str(sheet.cell(row, id_col).value).strip()
                for row in range(2, sheet.max_row + 1)
                if sheet.cell(row, id_col).value not in (None, "")
            }
        matches = fixture_ids & current_ids
        overlap = round(len(matches) / len(current_ids) * 100, 2)

        date_values: list[date] = []
        if date_col is not None:
            for row in range(2, sheet.max_row + 1):
                value = _as_date(sheet.cell(row, date_col).value)
                if value is not None:
                    date_values.append(value)

        min_date = min(date_values).isoformat() if date_values else ""
        max_date = max(date_values).isoformat() if date_values else ""

        explicit = EXPLICIT_ROLES.get(sheet.title)
        if explicit:
            classification, permitted = explicit
            if sheet.title == "Market Intelligence CURRENT":
                status = "EXACT_CURRENT_FIXTURE_ID_SET" if fixture_ids == current_ids else "BLOCKED_FIXTURE_ID_SET_MISMATCH"
            elif sheet.title in {"OMI REBUILD", "OMI REBUILD QA", "TFSI Research", "Research Forecast QA", "Schedule Reconciliation", "Market-Implied 1X2", "League Goal Environment QA", "League Form Cohort QA", "Team O1.5 Derivation QA", "Historical Goal Consensus QA", "Actuals Kickoff Reconciliation QA"} and fixture_ids:
                status = "EXACT_CURRENT_FIXTURE_ID_SET" if fixture_ids == current_ids else (
                    "PARTIAL_CURRENT_OVERLAP" if matches else "NO_CURRENT_FIXTURE_OVERLAP"
                )
            elif fixture_ids:
                status = "HISTORICAL_OR_NON_CURRENT_SET" if not matches else "CURRENT_OVERLAP_REQUIRES_REVIEW"
            else:
                status = "REFERENCE_OR_METADATA"
        elif fixture_ids == current_ids:
            classification = "CURRENT SUPPORTING DATA"
            status = "EXACT_CURRENT_FIXTURE_ID_SET"
            permitted = "Exact current Fixture-ID set. Confirm this tab's own source and pre-kickoff/research/production status before use."
        elif matches:
            classification = "MIXED / PARTIAL FIXTURE DATA"
            status = "PARTIAL_CURRENT_OVERLAP"
            permitted = "Not safe as a complete current fixture tab. Rebuild from the current exact Fixture-ID set before use."
        elif fixture_ids:
            classification = "HISTORICAL / DIFFERENT FIXTURE SET"
            status = "NO_CURRENT_FIXTURE_OVERLAP"
            permitted = "Historical or different-generation evidence only. Do not interpret as current-window fixtures or predictions."
        else:
            classification = "REFERENCE / AGGREGATE / METADATA"
            status = "NO_FIXTURE_ID_COLUMN"
            permitted = "Definitions, controls or aggregate summaries only; not an exact current fixture-level data source."

        if sheet.title == "Market Intelligence CURRENT" and fixture_ids != current_ids:
            permitted = "BLOCKED: CURRENT worksheet Fixture-ID set must exactly match the governed report spine."
        elif sheet.title == "TFSI Research":
            permitted = "Research-only descriptive score. Never substitute for Oracle V1.6 production probabilities or legacy LTSS_V1.1."
        elif sheet.title == "Historical Goal Consensus QA":
            permitted = "Exact current Fixture-ID keyed descriptive historical-goal baseline audit. Validate baseline type/sample IDs and chronology. This tab is empirical context only, not a probability or production forecast."
        elif sheet.title == "Actuals Kickoff Reconciliation QA":
            permitted = "Current verified-actuals subset. Exact Fixture ID/team/league/date identity is required; provider actual kickoff must be on the same UTC date, and result retrieval must occur strictly after that actual kickoff. Review nonzero kickoff offsets as delayed-start provenance, not schedule alterations."
        elif sheet.title == "OMI REBUILD":
            permitted = "Exact-ID formula mirror of CURRENT. It does not repair upstream missing source values."
        elif sheet.title == "OMI REBUILD QA":
            permitted = "Use usable coverage, unavailable, pending and blank counts separately. Row accounting alone is not field completeness."

        row = [
            sheet.title,
            classification,
            status,
            max_row,
            len(fixture_ids),
            len(matches),
            overlap,
            min_date,
            max_date,
            permitted,
            report_period_id,
        ]
        target.append(row)

    target.freeze_panes = "A2"
    target.auto_filter.ref = f"A1:K{target.max_row}"
    target.sheet_view.showGridLines = False
    widths = [32, 34, 31, 13, 18, 22, 18, 16, 16, 92, 31]
    for col, width in enumerate(widths, start=1):
        target.column_dimensions[chr(64 + col)].width = width
    target.row_dimensions[1].height = 34
    return {
        "status": "PASS",
        "sheet": SHEET_NAME,
        "mapped_worksheets": target.max_row - 1,
        "current_fixture_ids": len(current_ids),
        "report_period_id": report_period_id,
    }
