#!/usr/bin/env python3
"""Chronological historical backtest for TFSI_V1.0.

Replays the locked descriptive 0-100 TFSI formula from historical results.
All same-date fixtures are feature-built before any same-date result is added.
This is an offline research audit only; it creates no live predictions or
production/betting outputs.
"""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json
from collections import defaultdict, deque
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, spearmanr, binomtest
from sklearn.metrics import roc_auc_score

MOD_PATH = Path("research/six_field_forecasting/run_omi_six_field_walkforward.py")
SPEC = importlib.util.spec_from_file_location("oracle_walkforward", MOD_PATH)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

WEIGHTS = {
    "last5_ppg": 30.0,
    "last3_ppg": 20.0,
    "goal_balance": 20.0,
    "venue_ppg": 20.0,
    "h2h_points_share": 10.0,
}
H2H_WINDOW_DAYS = 730


def avg(values):
    return float(np.mean(values)) if values else None


def component_score(value, weight, coverage):
    if value is None or coverage <= 0:
        return None
    return (value, weight * coverage)


def score_team(last5, last3, venue, h2h_share, h2h_n):
    """Mirror TFSI_V1.0: fixed weights, missing components renormalised."""
    comps = {}
    if len(last5) >= 5:
        comps["last5_ppg"] = component_score(
            avg([r["ppg"] for r in last5[-5:]]) / 3.0 * 100.0, 30.0, 1.0
        )
        gf = avg([r["gf"] for r in last5[-5:]])
        ga = avg([r["ga"] for r in last5[-5:]])
        gd = max(-2.0, min(2.0, gf - ga))
        comps["goal_balance"] = component_score(50.0 + 25.0 * gd, 20.0, 1.0)
    if len(last3) >= 3:
        comps["last3_ppg"] = component_score(
            avg([r["ppg"] for r in last3[-3:]]) / 3.0 * 100.0, 20.0, 1.0
        )
    if len(venue) >= 3:
        n = min(len(venue[-5:]), 5)
        comps["venue_ppg"] = component_score(
            avg([r["ppg"] for r in venue[-5:]]) / 3.0 * 100.0,
            20.0,
            min(n / 5.0, 1.0),
        )
    if h2h_n >= 3 and h2h_share is not None:
        comps["h2h_points_share"] = component_score(
            h2h_share * 100.0, 10.0, min(h2h_n / 5.0, 1.0)
        )
    if "last5_ppg" not in comps or "last3_ppg" not in comps:
        return None, 0.0
    numerator = sum(v * effective for v, effective in comps.values())
    denominator = sum(effective for _, effective in comps.values())
    return (round(numerator / denominator, 1), round(denominator, 1)) if denominator else (None, 0.0)


def build_tfsi_rows(clean):
    teams = defaultdict(lambda: deque(maxlen=10))
    home_venue = defaultdict(lambda: deque(maxlen=10))
    away_venue = defaultdict(lambda: deque(maxlen=10))
    h2h = defaultdict(list)
    built = []
    dates = sorted({r["date"] for r in clean})
    for current_date in dates:
        current_day = date.fromisoformat(current_date)
        batch = [r for r in clean if r["date"] == current_date]
        prepared = []
        # Features for every fixture on the date are frozen before any results
        # from that same date enter the rolling histories.
        for r in batch:
            lg, home, away = r["league"], r["home"], r["away"]
            home_hist = list(teams[(lg, home)])
            away_hist = list(teams[(lg, away)])
            home_v = list(home_venue[(lg, home)])
            away_v = list(away_venue[(lg, away)])
            pair = tuple(sorted((home, away)))
            cutoff = current_day - timedelta(days=H2H_WINDOW_DAYS)
            meetings = [
                m for m in h2h[(lg, pair)]
                if cutoff <= date.fromisoformat(m["date"]) < current_day
            ]
            home_wins = away_wins = draws = 0
            for m in meetings:
                if m["home"] == home:
                    hg, ag = m["hg"], m["ag"]
                else:
                    hg, ag = m["ag"], m["hg"]
                if hg > ag:
                    home_wins += 1
                elif hg < ag:
                    away_wins += 1
                else:
                    draws += 1
            h2h_n = len(meetings)
            # Match the locked TFSI method exactly: (wins + 0.5 * draws) / N.
            home_share = ((home_wins + 0.5 * draws) / h2h_n) if h2h_n else None
            away_share = ((away_wins + 0.5 * draws) / h2h_n) if h2h_n else None
            home_score, home_coverage = score_team(
                home_hist[-5:], home_hist[-3:], home_v, home_share, h2h_n
            )
            away_score, away_coverage = score_team(
                away_hist[-5:], away_hist[-3:], away_v, away_share, h2h_n
            )
            last5_home_ppg = avg([x["ppg"] for x in home_hist[-5:]]) if len(home_hist) >= 5 else None
            last5_away_ppg = avg([x["ppg"] for x in away_hist[-5:]]) if len(away_hist) >= 5 else None
            prepared.append({
                **r,
                "home_tfsi": home_score,
                "away_tfsi": away_score,
                "tfsi_difference": round(home_score-away_score, 1) if home_score is not None and away_score is not None else None,
                "home_coverage": home_coverage,
                "away_coverage": away_coverage,
                "tfsi_confidence": min(home_coverage, away_coverage) if home_score is not None and away_score is not None else None,
                "h2h_n_2y": h2h_n,
                "last5_ppg_difference": (last5_home_ppg-last5_away_ppg) if last5_home_ppg is not None and last5_away_ppg is not None else None,
            })
        built.extend(prepared)
        # Only now append same-day results to the historical stores.
        for r in batch:
            lg, home, away = r["league"], r["home"], r["away"]
            hg, ag = r["hg"], r["ag"]
            home_ppg = 3 if hg > ag else 1 if hg == ag else 0
            away_ppg = 3 if ag > hg else 1 if hg == ag else 0
            home_stat = {"date": current_date, "gf": hg, "ga": ag, "ppg": home_ppg}
            away_stat = {"date": current_date, "gf": ag, "ga": hg, "ppg": away_ppg}
            teams[(lg, home)].append(home_stat)
            teams[(lg, away)].append(away_stat)
            home_venue[(lg, home)].append(home_stat)
            away_venue[(lg, away)].append(away_stat)
            h2h[(lg, tuple(sorted((home, away))))].append({
                "date": current_date, "home": home, "hg": hg, "ag": ag
            })
    return built


def outcome_metrics(rows):
    scored = [r for r in rows if r["tfsi_difference"] is not None]
    decisive = [r for r in scored if r["hg"] != r["ag"]]
    direction_hits = []
    baseline_hits = []
    paired_diffs = []
    paired_tfsi_correct = 0
    paired_baseline_correct = 0
    tfsi_only_correct = 0
    baseline_only_correct = 0
    all_home_auc_y = []
    all_home_auc_s = []
    all_away_auc_y = []
    all_away_auc_s = []
    for r in decisive:
        predicted_home = r["tfsi_difference"] > 0
        actual_home = r["hg"] > r["ag"]
        tfsi_ok = predicted_home == actual_home
        direction_hits.append(float(tfsi_ok))
        if r["last5_ppg_difference"] is not None:
            baseline_ok = (r["last5_ppg_difference"] > 0) == actual_home
            baseline_hits.append(float(baseline_ok))
            paired_diffs.append(float(tfsi_ok) - float(baseline_ok))
            paired_tfsi_correct += int(tfsi_ok)
            paired_baseline_correct += int(baseline_ok)
            if tfsi_ok and not baseline_ok:
                tfsi_only_correct += 1
            elif baseline_ok and not tfsi_ok:
                baseline_only_correct += 1
    for r in scored:
        all_home_auc_y.append(int(r["hg"] > r["ag"]))
        all_home_auc_s.append(float(r["tfsi_difference"]))
        all_away_auc_y.append(int(r["ag"] > r["hg"]))
        all_away_auc_s.append(float(-r["tfsi_difference"]))
    gd = np.array([r["hg"]-r["ag"] for r in scored], dtype=float)
    diff = np.array([r["tfsi_difference"] for r in scored], dtype=float)
    pearson = float(pearsonr(diff, gd).statistic) if len(scored) > 2 and np.std(diff)>0 and np.std(gd)>0 else None
    spearman = float(spearmanr(diff, gd).statistic) if len(scored) > 2 and np.std(diff)>0 and np.std(gd)>0 else None
    home_auc = float(roc_auc_score(all_home_auc_y, all_home_auc_s)) if len(set(all_home_auc_y)) == 2 else None
    away_auc = float(roc_auc_score(all_away_auc_y, all_away_auc_s)) if len(set(all_away_auc_y)) == 2 else None
    n_dec = len(direction_hits)
    direction_acc = float(np.mean(direction_hits)) if n_dec else None
    base_acc = float(np.mean(baseline_hits)) if baseline_hits else None
    paired_lift_pp = 100.0 * float(np.mean(paired_diffs)) if paired_diffs else None
    if paired_diffs:
        discordant = tfsi_only_correct + baseline_only_correct
        mcnemar_p = float(binomtest(min(tfsi_only_correct, baseline_only_correct), discordant, p=0.5).pvalue) if discordant else 1.0
        rng = np.random.default_rng(20261204)
        arr = np.asarray(paired_diffs, dtype=float)
        boot = np.empty(5000, dtype=float)
        for b in range(len(boot)):
            boot[b] = 100.0 * float(np.mean(arr[rng.integers(0, len(arr), size=len(arr))]))
        lift_ci = [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]
    else:
        mcnemar_p = None
        lift_ci = [None, None]
    return {
        "fixture_rows": len(rows),
        "numeric_both_team_scores": len(scored),
        "score_coverage_pct": 100.0*len(scored)/len(rows) if rows else None,
        "decisive_fixtures": n_dec,
        "draws_in_scored_cohort": len(scored)-n_dec,
        "directional_accuracy_decisive_pct": 100.0*direction_acc if direction_acc is not None else None,
        "directional_accuracy_95ci_pct": MOD.wilson(direction_acc,n_dec) if n_dec else [None,None],
        "last5_ppg_baseline_directional_accuracy_decisive_pct": 100.0*base_acc if base_acc is not None else None,
        "tfsi_minus_last5_direction_lift_pp": 100.0*(direction_acc-base_acc) if direction_acc is not None and base_acc is not None else None,
        "paired_baseline_comparison_n":len(paired_diffs),
        "paired_tfsi_correct_n":paired_tfsi_correct,
        "paired_last5_baseline_correct_n":paired_baseline_correct,
        "paired_tfsi_only_correct_n":tfsi_only_correct,
        "paired_last5_only_correct_n":baseline_only_correct,
        "paired_directional_lift_95ci_pp":lift_ci,
        "paired_directional_mcnemar_exact_p":mcnemar_p,
        "home_win_auc_vs_rest": home_auc,
        "away_win_auc_vs_rest": away_auc,
        "pearson_corr_tfsi_difference_vs_goal_difference": pearson,
        "spearman_corr_tfsi_difference_vs_goal_difference": spearman,
        "mean_tfsi_difference": float(np.mean(diff)) if len(diff) else None,
        "median_absolute_tfsi_difference": float(np.median(np.abs(diff))) if len(diff) else None,
        "mean_evidence_weight_coverage": float(np.mean([r["tfsi_confidence"] for r in scored])) if scored else None,
        "h2h_included_fixture_pct": 100.0*sum(r["h2h_n_2y"]>=3 for r in scored)/len(scored) if scored else None,
    }


def band_table(rows):
    bands = [(-100,-20),(-20,-10),(-10,-5),(-5,0),(0,5),(5,10),(10,20),(20,100)]
    out=[]
    for lo,hi in bands:
        cohort=[r for r in rows if r["tfsi_difference"] is not None and lo <= r["tfsi_difference"] < hi]
        if not cohort: continue
        out.append({
            "difference_band": f"[{lo},{hi})",
            "n":len(cohort),
            "home_win_pct":100.0*sum(r["hg"]>r["ag"] for r in cohort)/len(cohort),
            "draw_pct":100.0*sum(r["hg"]==r["ag"] for r in cohort)/len(cohort),
            "away_win_pct":100.0*sum(r["hg"]<r["ag"] for r in cohort)/len(cohort),
            "mean_goal_difference":float(np.mean([r["hg"]-r["ag"] for r in cohort])),
        })
    return out


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--matches",required=True)
    ap.add_argument("--results-dir",required=True)
    ap.add_argument("--validation-start",default="2025-06-01")
    ap.add_argument("--holdout-start",default="2026-04-01")
    args=ap.parse_args()
    source=Path(args.matches)
    raw=list(csv.DictReader(source.open(newline="",encoding="utf-8-sig")))
    required={"match_id","date","league_code","home_team","away_team","home_goals","away_goals"}
    if not raw or required-set(raw[0]):
        raise SystemExit("TFSI_BACKTEST_REQUIRED_COLUMNS_MISSING")
    exclusions={"invalid_match_id":0,"invalid_date":0,"invalid_score":0,"invalid_team":0,"invalid_league":0}
    clean=[]
    for r in raw:
        try: d=date.fromisoformat(str(r.get("date",""))[:10]).isoformat()
        except Exception: exclusions["invalid_date"]+=1; continue
        hg,ag=MOD.num(r,"home_goals"),MOD.num(r,"away_goals")
        if hg is None or ag is None or min(hg,ag)<0 or max(hg,ag)>12 or int(hg)!=hg or int(ag)!=ag:
            exclusions["invalid_score"]+=1; continue
        rh,ra=str(r.get("home_team","")),str(r.get("away_team",""))
        if MOD.invalid_team_name(rh) or MOD.invalid_team_name(ra):
            exclusions["invalid_team"]+=1; continue
        h,a=MOD.normalise_team(rh),MOD.normalise_team(ra)
        lg=str(r.get("league_code","")).strip().upper()
        if not lg or not h or not a or h==a:
            exclusions["invalid_league" if not lg else "invalid_team"]+=1; continue
        mid=str(r.get("match_id") or "").strip()
        if not mid:
            exclusions["invalid_match_id"]+=1
            continue
        clean.append({"match_id":mid,"date":d,"league":lg,"home":h,"away":a,"hg":int(hg),"ag":int(ag)})
    clean.sort(key=lambda r:(r["date"],r["league"],r["home"],r["away"]))
    match_ids=[r["match_id"] for r in clean]
    if len(match_ids)!=len(set(match_ids)):
        raise SystemExit("TFSI_BACKTEST_DUPLICATE_MATCH_ID")
    unique={}
    for r in clean:
        key=(r["date"],r["league"],r["home"],r["away"])
        score=(r["hg"],r["ag"],r["match_id"])
        if key in unique:
            raise SystemExit("TFSI_BACKTEST_DUPLICATE_EXACT_FIXTURE_KEY")
        unique[key]=score
    dedup=clean
    rows=build_tfsi_rows(dedup)
    validation=[r for r in rows if args.validation_start<=r["date"]<args.holdout_start]
    holdout=[r for r in rows if r["date"]>=args.holdout_start]
    pooled=[r for r in rows if r["date"]>=args.validation_start]
    by_league=[]
    for lg in sorted({r["league"] for r in holdout}):
        cohort=[r for r in holdout if r["league"]==lg]
        if len(cohort)>=30:
            by_league.append({"league":lg,**outcome_metrics(cohort)})
    report={
        "experiment":"TFSI_V1.0_CHRONOLOGICAL_HISTORICAL_BACKTEST",
        "method_version":"TFSI_V1.0",
        "method_formula":"L5 PPG 30%; L3 PPG 20%; L5 goal balance 20%; venue PPG 20%; same-league 2Y H2H points share 10% when N>=3; available weights renormalised; core L3 and L5 required.",
        "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_rows":len(raw),
        "clean_unique_matches":len(dedup),
        "unique_match_ids":len({r["match_id"] for r in dedup}),
        "league_count":len({r["league"] for r in dedup}),
        "date_range":[dedup[0]["date"],dedup[-1]["date"]] if dedup else [None,None],
        "exclusions":exclusions,
        "validation_period":[args.validation_start,(date.fromisoformat(args.holdout_start)-timedelta(days=1)).isoformat()],
        "holdout_period":[args.holdout_start,dedup[-1]["date"] if dedup else None],
        "validation":outcome_metrics(validation),
        "untouched_holdout":outcome_metrics(holdout),
        "all_oos_since_validation_start":outcome_metrics(pooled),
        "holdout_strength_difference_bands":band_table(holdout),
        "holdout_by_league":by_league,
        "chronology":{"strict_prior_date_features":True,"same_date_batching":True,"future_feature_leakage":False,"random_split":False},
        "interpretation":"TFSI is a descriptive 0-100 strength index, not a calibrated match probability. Directional accuracy is measured only on decisive matches; draws are reported separately. Home/away AUC and score-difference correlations are rank/discrimination diagnostics, not betting probabilities.",
        "status":"RESEARCH_ONLY_NOT_PROMOTED",
        "oracle_v1_6_changed":False,
        "betting_eligible":False,
        "current_report_numeric_admission":False,
    }
    out=Path(args.results_dir);out.mkdir(parents=True,exist_ok=True)
    (out/"tfsi_v1_historical_backtest.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    with (out/"tfsi_v1_holdout_by_league.csv").open("w",newline="",encoding="utf-8") as f:
        fields=list(by_league[0].keys()) if by_league else ["league","fixture_rows"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(by_league)
    with (out/"tfsi_v1_holdout_strength_bands.csv").open("w",newline="",encoding="utf-8") as f:
        bands=report["holdout_strength_difference_bands"]
        fields=list(bands[0].keys()) if bands else ["difference_band","n"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(bands)
    print(json.dumps({
        "validation":report["validation"],
        "untouched_holdout":report["untouched_holdout"],
        "holdout_by_league_n":len(by_league),
        "status":report["status"]
    },indent=2,allow_nan=False))


if __name__=="__main__":
    main()
