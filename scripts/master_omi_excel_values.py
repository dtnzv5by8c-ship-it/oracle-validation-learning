"""Excel value typing rules for formula-ready Master OMI inputs."""
from __future__ import annotations

from datetime import datetime
from typing import Any


numeric_headers = {
    # Oracle market outputs (promoted only when V1.6 production certification passes).
    "BTTS Yes","Home 1X","Away X2","Over 1.5","Over 2.5","Under 4.5",
    "Home over 1.5 goals","Away over 1.5 goals",
    "Home 1X + Over 1.5","Away X2 + Over 1.5",
    "Home 1X + Under 4.5","Away X2 + Under 4.5",
    "M-1UP Home","M-1UP Away","Draw Probability (derived)",
    # H2H summaries and samples.
    "H2H Avg Total Goals","H2H Current Home Avg Goals","H2H Current Away Avg Goals",
    "H2H Avg Total Goals (2Y Available)","H2H Sample N (2Y Available)",
    # Last-5 / venue / last-3 numeric inputs.
    "Home Last-5 N","Home Goals For Avg","Home Goals Against Avg","Home Points Per Game",
    "Home-at-Home N","Away Last-5 N","Away Goals For Avg","Away Goals Against Avg","Away Points Per Game",
    "Away-Away N","Home League Position","Away League Position",
    "HOME_LAST_3_PPG","HOME_LAST_3_POINTS","HOME_LAST_3_GF","HOME_LAST_3_GA","HOME_LAST_3_SAMPLE",
    "AWAY_LAST_3_PPG","AWAY_LAST_3_POINTS","AWAY_LAST_3_GF","AWAY_LAST_3_GA","AWAY_LAST_3_SAMPLE",
    # FootyStats team-season / venue values.
    "FootyStats Home Last 5 PPG","FootyStats Away Last 5 PPG",
    "FootyStats Home Last 5 GF/M","FootyStats Away Last 5 GF/M",
    "FootyStats Home Last 5 GA/M","FootyStats Away Last 5 GA/M",
    "FootyStats Home Last 5 Total Goals AVG","FootyStats Away Last 5 Total Goals AVG",
    "FootyStats Home Venue PPG","FootyStats Away Venue PPG",
    "FootyStats Home Venue GF/M","FootyStats Away Venue GF/M",
    "FootyStats Home Venue GA/M","FootyStats Away Venue GA/M",
    "FootyStats Home League Position","FootyStats Away League Position",
    "FootyStats Home BTTS %","FootyStats Away BTTS %",
    "FootyStats Home O1.5 Match %","FootyStats Away O1.5 Match %",
    "FootyStats Home O2.5 Match %","FootyStats Away O2.5 Match %",
    "FootyStats Home O3.5 Match %","FootyStats Away O3.5 Match %",
    "FootyStats Home U4.5 Match %","FootyStats Away U4.5 Match %",
    "FootyStats Home Team O1.5 %","FootyStats Away Team O1.5 %",
    "FootyStats Home Clean Sheet %","FootyStats Away Clean Sheet %",
    "FootyStats Home Failed To Score %","FootyStats Away Failed To Score %",
    "FootyStats Home Overall Sample N","FootyStats Away Overall Sample N",
    "FootyStats Home Venue Sample N","FootyStats Away Venue Sample N",
    "FootyStats Pre-Match Avg Goals (Empirical)","FootyStats Pre-Match BTTS % (Empirical)",
    "FootyStats Pre-Match O0.5 %","FootyStats Pre-Match O1.5 % (Empirical)",
    "FootyStats Pre-Match O2.5 % (Empirical)","FootyStats Pre-Match O3.5 %",
    "FootyStats Pre-Match O4.5 %","FootyStats Pre-Match U1.5 % (Derived)",
    "FootyStats Pre-Match U2.5 % (Derived)","FootyStats Pre-Match U3.5 %",
    "FootyStats Pre-Match U4.5 % (Empirical)",
    "FootyStats Home xG For AVG (Provider)","FootyStats Away xG For AVG (Provider)",
    # Historical goal context / sample sizes / provider xG.
    "FootyStats League Avg Home Goals (2Y)","FootyStats League Avg Away Goals (2Y)",
    "FootyStats League Avg Total Goals (2Y)","FootyStats League Sample N (2Y)",
    "FootyStats Pre-Fixture League Goal Avg","FootyStats Current vs 2Y Goal Environment %",
    "FootyStats Current vs Prior-Year Same-Month %",
    "FootyStats Latest Season League Home Avg Goals","FootyStats Latest Season League Away Avg Goals",
    "FootyStats Latest Season League Total Avg Goals","FootyStats Latest Season League Sample N",
    "Prior-Year Same-Month Home Avg Goals","Prior-Year Same-Month Away Avg Goals",
    "Prior-Year Same-Month Total Goals","Prior-Year Same-Month Sample N",
    "Pre-Fixture League Goal Avg","Current vs 2Y Goal Environment %",
    "Current vs Prior-Year Same-Month %",
    "Home Historical Home Scoring Avg","Home Historical Home Conceding Avg",
    "Away Historical Away Scoring Avg","Away Historical Away Conceding Avg",
    "Latest Season League Home Avg Goals","Latest Season League Away Avg Goals",
    "Latest Season League Total Avg Goals","Latest Season League Sample N",
    "Latest Season Home Team Home Scoring Avg","Latest Season Home Team Home Conceding Avg",
    "Latest Season Away Team Away Scoring Avg","Latest Season Away Team Away Conceding Avg",
    "Latest Season vs 2Y Goal Environment %",
    # Actual results, risk / scoring data.
    "Actual Home Goals","Actual Away Goals","Actual Total Goals",
    "League Recent Avg Goals (Team-Form)","League Form Sample (Teams)",
    "Home Form Rank (League)","Away Form Rank (League)",
    "Home Form PPG","Away Form PPG","Form PPG Differential",
}
integer_headers = {
    "H2H Sample N (2Y Available)","Home Last-5 N","Home-at-Home N","Away Last-5 N","Away-Away N",
    "FootyStats Home Overall Sample N","FootyStats Away Overall Sample N",
    "FootyStats Home Venue Sample N","FootyStats Away Venue Sample N",
    "FootyStats League Sample N (2Y)","FootyStats Latest Season League Sample N",
    "Prior-Year Same-Month Sample N","Latest Season League Sample N",
    "HOME_LAST_3_POINTS","HOME_LAST_3_SAMPLE","AWAY_LAST_3_POINTS","AWAY_LAST_3_SAMPLE",
    "Actual Home Goals","Actual Away Goals","Actual Total Goals","League Form Sample (Teams)",
    "Home Form Rank (League)","Away Form Rank (League)",
}

def excel_typed_value(header, value):
    """Write formula inputs as numeric/date Excel cells without coercing status text."""
    if value is None:
        return None
    if isinstance(value, str):
        stripped=value.strip()
        if not stripped:
            return None
        upper=stripped.upper()
        if upper.startswith(("UNAVAILABLE","NO BET","RESEARCH_ONLY","PENDING","NOT AVAILABLE")):
            return stripped
        if header=="Fixture Date":
            try:
                return datetime.strptime(stripped[:10],"%Y-%m-%d")
            except ValueError:
                die("MASTER_OMI_BLOCKED_FIXTURE_DATE_INVALID", value=stripped)
        if header in numeric_headers:
            try:
                numeric=float(stripped.replace(",",""))
            except ValueError:
                # Explicit source classifications remain text; unexplained non-numeric
                # values in a numeric field are blocked rather than silently copied.
                die("MASTER_OMI_BLOCKED_NON_NUMERIC_VALUE_IN_NUMERIC_FIELD",
                    header=header,value=stripped)
            if header in integer_headers:
                if not numeric.is_integer():
                    die("MASTER_OMI_BLOCKED_NON_INTEGER_VALUE_IN_COUNT_FIELD",
                        header=header,value=stripped)
                return int(numeric)
            return numeric
    elif header in integer_headers and isinstance(value,(int,float)):
        if int(value)!=value:
            die("MASTER_OMI_BLOCKED_NON_INTEGER_VALUE_IN_COUNT_FIELD",header=header,value=value)
        return int(value)
    return value



def excel_typed_value(header: str, value: Any) -> Any:
    """Coerce governed numeric/date inputs; preserve explicit status strings.

    Unknown non-empty text in a numeric field raises ValueError so the caller can
    fail closed rather than silently write text that Excel formulas ignore.
    """
    if value is None:
        return None
    if isinstance(value,str):
        stripped=value.strip()
        if not stripped:
            return None
        upper=stripped.upper()
        if upper.startswith((
            "UNAVAILABLE","NO BET","RESEARCH_ONLY","PENDING",
            "NOT AVAILABLE","NOT_AVAILABLE","N/A","MISSING","INSUFFICIENT"
        )):
            return stripped
        if header=="Fixture Date":
            try:
                return datetime.strptime(stripped[:10],"%Y-%m-%d")
            except ValueError as exc:
                raise ValueError(f"FIXTURE_DATE_INVALID: {stripped}") from exc
        if header in numeric_headers:
            try:
                numeric=float(stripped.replace(",",""))
            except ValueError as exc:
                raise ValueError(f"NON_NUMERIC_VALUE_IN_NUMERIC_FIELD: {header}={stripped}") from exc
            if header in integer_headers:
                if not numeric.is_integer():
                    raise ValueError(f"NON_INTEGER_VALUE_IN_COUNT_FIELD: {header}={stripped}")
                return int(numeric)
            return numeric
    elif header in integer_headers and isinstance(value,(int,float)):
        if int(value)!=value:
            raise ValueError(f"NON_INTEGER_VALUE_IN_COUNT_FIELD: {header}={value}")
        return int(value)
    return value
