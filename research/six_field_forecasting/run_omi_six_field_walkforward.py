#!/usr/bin/env python3
"""Six-field OMI research model: expanding weekly walk-forward, no same-day leakage.

Research only. Never writes to Oracle V1.6 or canonical ledgers.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, re, unicodedata
from collections import defaultdict, deque
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import PoissonRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

WARMUP_START = "2025-06-01"
HOLDOUT_START = "2026-04-01"
MIN_TRAIN = 1000
MAX_GOALS = 20
ALPHA = 2.0

def normalise_team(value: str) -> str:
    s = re.sub(r"^\s*\d{1,2}:\d{2}\s+", "", str(value or ""))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def invalid_team_name(raw: str) -> bool:
    s = str(raw or "").strip()
    if not s or "\ufffd" in s:
        return True
    # Known standings/play-off table corruption in the source export.
    if re.search(r"\s+\d{1,2}\s+\d{1,2}\s+\d{1,2}\s+\d{1,2}(?:\s|$)", s):
        return True
    if re.fullmatch(r"\d{1,3}(?:\s+(?:Championship|Relegation|Promotion)\s+Playoff)?", s, re.I):
        return True
    return False

def num(row, key):
    v = row.get(key, "")
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except Exception:
        return None

def avg(values, default=np.nan):
    z = [float(x) for x in values if x is not None and math.isfinite(float(x))]
    return float(np.mean(z)) if z else default

def shrink(value, n, prior, k=8.0):
    if value is None or not math.isfinite(float(value)):
        return float(prior)
    return (n * float(value) + k * float(prior)) / (n + k)

def history_features(hist, prefix, windows=(3,5,10)):
    out = {}
    for n in windows:
        rows = list(hist)[-n:]
        out[f"{prefix}_n{n}"] = len(rows)
        for field in ("gf","ga","gd","ppg","shots_for","shots_against","sot_for","sot_against","btts","over25"):
            out[f"{prefix}_{field}{n}"] = avg([r[field] for r in rows])
    return out

def poisson_pmf(lam, maximum=MAX_GOALS):
    lam = max(0.05, min(5.5, float(lam)))
    p = np.zeros(maximum + 1, dtype=float)
    p[0] = math.exp(-lam)
    for k in range(1, maximum):
        p[k] = p[k-1] * lam / k
    p[maximum] = max(0.0, 1.0 - float(p[:maximum].sum()))
    p /= p.sum()
    return p

def scoreline_distribution(lambda_home, lambda_away, gamma=1.0):
    ph, pa = poisson_pmf(lambda_home), poisson_pmf(lambda_away)
    matrix = np.outer(ph, pa)
    # Joint scoreline temperature/power calibration; renormalise the full matrix
    # so total, 1X2 and LOW/HIGH marginals remain coherent.
    if gamma != 1.0:
        matrix = np.power(np.maximum(matrix, 1e-300), float(gamma))
        matrix /= matrix.sum()
    total = np.zeros(2 * MAX_GOALS + 1, dtype=float)
    home = draw = away = 0.0
    for h in range(MAX_GOALS + 1):
        for a in range(MAX_GOALS + 1):
            p = float(matrix[h,a])
            total[min(2 * MAX_GOALS, h+a)] += p
            if h > a: home += p
            elif h == a: draw += p
            else: away += p
    low = float(total[:3].sum())
    high = max(0.0, 1.0-low)
    mode = int(np.argmax(total))
    one = [home, draw, away]
    outcome = int(np.argmax(one))
    profile = 0 if low >= high else 1
    return {
        "lambda_home": float(lambda_home), "lambda_away": float(lambda_away),
        "expected_total": float(lambda_home + lambda_away),
        "total_distribution": total.tolist(), "modal_total": mode,
        "modal_total_probability": float(total[mode]),
        "p_home": home, "p_draw": draw, "p_away": away,
        "predicted_outcome": ("HOME_WIN","DRAW","AWAY_WIN")[outcome],
        "outcome_index": outcome, "outcome_probability": float(one[outcome]),
        "p_low": low, "p_high": high,
        "scoring_profile": ("LOW","HIGH")[profile],
        "scoring_profile_index": profile,
        "scoring_profile_probability": float(max(low,high)),
        "distribution_sum": float(total.sum()),
        "outcome_sum": float(sum(one)),
        "profile_sum": float(low+high),
    }

def build_point_in_time_rows(clean):
    teams = defaultdict(lambda: deque(maxlen=10))
    home_venue = defaultdict(lambda: deque(maxlen=10))
    away_venue = defaultdict(lambda: deque(maxlen=10))
    leagues = defaultdict(lambda: deque(maxlen=300))
    h2h = defaultdict(lambda: deque(maxlen=10))
    built = []

    dates = sorted({r["date"] for r in clean})
    for current_date in dates:
        batch = [r for r in clean if r["date"] == current_date]
        prepared = []
        for r in batch:
            lg, h, a = r["league"], r["home"], r["away"]
            lh = list(leagues[lg])
            global_prior_h = 1.45
            global_prior_a = 1.15
            lhome = shrink(avg([x["hg"] for x in lh], None), len(lh), global_prior_h, 20)
            laway = shrink(avg([x["ag"] for x in lh], None), len(lh), global_prior_a, 20)
            feat = {
                "league": lg, "date": current_date, "home": h, "away": a,
                "league_home_avg": lhome, "league_away_avg": laway,
                "league_total_avg": lhome+laway, "league_matches_prior": len(lh),
            }
            feat.update(history_features(teams[(lg,h)], "home"))
            feat.update(history_features(teams[(lg,a)], "away"))
            feat.update(history_features(home_venue[(lg,h)], "home_v5", windows=(5,)))
            feat.update(history_features(away_venue[(lg,a)], "away_v5", windows=(5,)))
            pair = tuple(sorted((h,a)))
            ph = list(h2h[(lg,pair)])
            oriented_home, oriented_away = [], []
            for old in ph:
                if old["home"] == h:
                    oriented_home.append(old["hg"]); oriented_away.append(old["ag"])
                else:
                    oriented_home.append(old["ag"]); oriented_away.append(old["hg"])
            feat.update({
                "h2h_n": len(ph),
                "h2h_home_goals": avg(oriented_home),
                "h2h_away_goals": avg(oriented_away),
                "h2h_total_goals": avg([x["hg"]+x["ag"] for x in ph]),
                "h2h_btts": avg([int(x["hg"]>0 and x["ag"]>0) for x in ph]),
                "h2h_over25": avg([int(x["hg"]+x["ag"]>2) for x in ph]),
                "h2h_home_win": avg([int((x["hg"]>x["ag"]) if x["home"]==h else (x["ag"]>x["hg"])) for x in ph]),
            })
            prepared.append((r,feat))

        # Critical: update all histories only after every fixture on this date has
        # captured features. Thus no fixture can see a same-date result.
        for r, feat in prepared:
            built.append({
                **feat, "home_goals": r["hg"], "away_goals": r["ag"],
                "total_goals": r["hg"]+r["ag"],
                "result": "H" if r["hg"]>r["ag"] else "D" if r["hg"]==r["ag"] else "A",
                "low_high": "LOW" if r["hg"]+r["ag"]<=2 else "HIGH",
            })
        for r, feat in prepared:
            lg,h,a=r["league"],r["home"],r["away"]
            total=r["hg"]+r["ag"]
            home_stat = {
                "gf":r["hg"],"ga":r["ag"],"gd":r["hg"]-r["ag"],
                "ppg":3 if r["hg"]>r["ag"] else 1 if r["hg"]==r["ag"] else 0,
                "shots_for":r["home_shots"],"shots_against":r["away_shots"],
                "sot_for":r["home_sot"],"sot_against":r["away_sot"],
                "btts":int(r["hg"]>0 and r["ag"]>0),"over25":int(total>2),
            }
            away_stat = {
                "gf":r["ag"],"ga":r["hg"],"gd":r["ag"]-r["hg"],
                "ppg":3 if r["ag"]>r["hg"] else 1 if r["ag"]==r["hg"] else 0,
                "shots_for":r["away_shots"],"shots_against":r["home_shots"],
                "sot_for":r["away_sot"],"sot_against":r["home_sot"],
                "btts":int(r["hg"]>0 and r["ag"]>0),"over25":int(total>2),
            }
            teams[(lg,h)].append(home_stat); teams[(lg,a)].append(away_stat)
            home_venue[(lg,h)].append(home_stat); away_venue[(lg,a)].append(away_stat)
            leagues[lg].append({"hg":r["hg"],"ag":r["ag"]})
            h2h[(lg,tuple(sorted((h,a))))].append({"home":h,"hg":r["hg"],"ag":r["ag"]})
    return pd.DataFrame(built)

def feature_groups(X):
    cols = list(X.columns)
    base = [c for c in cols if c.startswith("league_")]
    recent = [c for c in cols if re.match(r"^(home|away)_(n|gf|ga|gd|ppg|shots_|sot_|btts|over25)", c)]
    venue = [c for c in cols if c.startswith(("home_v5_","away_v5_"))]
    h2h = [c for c in cols if c.startswith("h2h_")]
    return {
        "league_baseline": base,
        "recent_form": sorted(set(base+recent)),
        "venue_form": sorted(set(base+venue)),
        "recent_plus_venue": sorted(set(base+recent+venue)),
        "recent_venue_h2h": sorted(set(base+recent+venue+h2h)),
    }

def fit_predict(train_x, test_x, train_y):
    model = make_pipeline(
        SimpleImputer(strategy="median", keep_empty_features=True),
        StandardScaler(),
        PoissonRegressor(alpha=ALPHA, max_iter=500),
    )
    model.fit(train_x, train_y)
    return np.clip(model.predict(test_x), 0.05, 5.5)

def wilson(p, n):
    if not n: return [None,None]
    z=1.96; den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [100*(center-half),100*(center+half)]

def evaluate(rows):
    if not rows: return {"n":0}
    y_total=np.array([r["actual_total"] for r in rows],dtype=float)
    exp_total=np.array([r["expected_total"] for r in rows],dtype=float)
    modal_hit=np.array([r["modal_total"]==r["actual_total"] for r in rows],dtype=float)
    actual_1x2=np.array([r["actual_outcome"] for r in rows],dtype=int)
    pred_1x2=np.array([r["outcome_index"] for r in rows],dtype=int)
    probs=np.array([[r["p_home"],r["p_draw"],r["p_away"]] for r in rows],dtype=float)
    yprofile=np.array([r["actual_profile"] for r in rows],dtype=int)
    p_low=np.array([r["p_low"] for r in rows],dtype=float)
    p_high=np.array([r["p_high"] for r in rows],dtype=float)
    pred_profile=np.array([r["scoring_profile_index"] for r in rows],dtype=int)
    n=len(rows)
    total_ll=float(np.mean([-math.log(max(1e-15,r["total_distribution"][min(r["actual_total"],len(r["total_distribution"])-1)])) for r in rows]))
    cdf_sq=[]
    for r in rows:
        c=np.cumsum(np.array(r["total_distribution"],dtype=float))
        obs=np.array([1.0 if r["actual_total"]<=k else 0.0 for k in range(len(c))])
        cdf_sq.append(float(np.mean((c-obs)**2)))
    one_ll=float(np.mean([-math.log(max(1e-15,probs[i,actual_1x2[i]])) for i in range(n)]))
    one_brier=float(np.mean(np.sum((probs-np.eye(3)[actual_1x2])**2,axis=1)))
    recalls=[]
    for k in range(3):
        mask=actual_1x2==k
        if mask.any(): recalls.append(float(np.mean(pred_1x2[mask]==k)))
    selected_prob=np.where(pred_profile==0,p_low,p_high)
    profile_hit=(pred_profile==yprofile).astype(float)
    selected_outcome_prob=probs.max(axis=1)
    outcome_hit=(pred_1x2==actual_1x2).astype(float)
    modal_total_prob=np.array([r["modal_total_probability"] for r in rows],dtype=float)
    modal_total_hit=(modal_hit).astype(float)
    bins=[]
    for b in range(10):
        mask=(selected_prob>=b/10)&(selected_prob<((b+1)/10 if b<9 else 1.000001))
        if mask.any():
            bins.append((int(mask.sum()),float(np.mean(selected_prob[mask])),float(np.mean(profile_hit[mask]))))
    ece=float(sum(k/n*abs(hit-conf) for k,conf,hit in bins))
    def ece_for(probabilities, outcomes):
        value=0.0
        for b in range(10):
            mask=(probabilities>=b/10)&(probabilities<((b+1)/10 if b<9 else 1.000001))
            if mask.any():
                value += float(mask.sum())/n * abs(float(outcomes[mask].mean())-float(probabilities[mask].mean()))
        return value
    ece_outcome=ece_for(selected_outcome_prob,outcome_hit)
    ece_modal_total=ece_for(modal_total_prob,modal_total_hit)
    low_brier=float(np.mean((p_high-yprofile)**2))
    return {
        "n":n,
        "exact_modal_total_hit_pct":100*float(modal_hit.mean()),
        "exact_modal_total_hit_95ci_pct":wilson(float(modal_hit.mean()),n),
        "expected_total_goals_mae":float(np.mean(np.abs(exp_total-y_total))),
        "expected_total_goals_rmse":float(np.sqrt(np.mean((exp_total-y_total)**2))),
        "total_distribution_logloss":total_ll,
        "total_ranked_probability_score":float(np.mean(cdf_sq)),
        "one_x_two_accuracy_pct":100*float(np.mean(pred_1x2==actual_1x2)),
        "one_x_two_accuracy_95ci_pct":wilson(float(np.mean(pred_1x2==actual_1x2)),n),
        "one_x_two_balanced_accuracy_pct":100*float(np.mean(recalls)) if recalls else None,
        "one_x_two_multiclass_brier":one_brier,
        "one_x_two_logloss":one_ll,
        "low_high_accuracy_pct":100*float(np.mean(pred_profile==yprofile)),
        "low_high_accuracy_95ci_pct":wilson(float(np.mean(pred_profile==yprofile)),n),
        "low_high_brier":low_brier,
        "low_high_logloss":float(np.mean([-math.log(max(1e-15,p_low[i] if yprofile[i]==0 else p_high[i])) for i in range(n)])),
        "low_high_ece":ece,
        "selected_outcome_ece":ece_outcome,
        "modal_total_hit_ece":ece_modal_total,
        "probability_mass_min":float(min(min(r["distribution_sum"],r["outcome_sum"],r["profile_sum"]) for r in rows)),
        "probability_mass_max":float(max(max(r["distribution_sum"],r["outcome_sum"],r["profile_sum"]) for r in rows)),
    }

def monday(date_text):
    d=date.fromisoformat(date_text)
    return (d-timedelta(days=d.weekday())).isoformat()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--matches",required=True)
    ap.add_argument("--out-dir",required=True)
    ap.add_argument("--test-start",default=WARMUP_START)
    ap.add_argument("--holdout-start",default=HOLDOUT_START)
    args=ap.parse_args()
    raw_rows=list(csv.DictReader(open(args.matches,newline="",encoding="utf-8-sig")))
    required={"date","league_code","home_team","away_team","home_goals","away_goals"}
    if not raw_rows or required-set(raw_rows[0]):
        raise SystemExit("DATA_GATED: missing required source columns")
    source_sha=hashlib.sha256(Path(args.matches).read_bytes()).hexdigest()
    clean=[]; exclusions={"invalid_date":0,"invalid_score":0,"invalid_team_identity":0,"invalid_league":0}
    for row in raw_rows:
        try: d=date.fromisoformat(str(row.get("date",""))[:10]).isoformat()
        except Exception: exclusions["invalid_date"]+=1; continue
        hg,ag=num(row,"home_goals"),num(row,"away_goals")
        if hg is None or ag is None or hg<0 or ag<0 or hg>12 or ag>12 or int(hg)!=hg or int(ag)!=ag:
            exclusions["invalid_score"]+=1; continue
        raw_h,raw_a=str(row.get("home_team","")),str(row.get("away_team",""))
        if invalid_team_name(raw_h) or invalid_team_name(raw_a):
            exclusions["invalid_team_identity"]+=1; continue
        h,a=normalise_team(raw_h),normalise_team(raw_a)
        lg=str(row.get("league_code","")).strip().upper()
        if not lg: exclusions["invalid_league"]+=1; continue
        if not h or not a or h==a:
            exclusions["invalid_team_identity"]+=1; continue
        clean.append({
            "date":d,"league":lg,"home":h,"away":a,"hg":int(hg),"ag":int(ag),
            "home_shots":num(row,"home_shots"),"away_shots":num(row,"away_shots"),
            "home_sot":num(row,"home_sot"),"away_sot":num(row,"away_sot"),
        })
    clean.sort(key=lambda r:(r["date"],r["league"],r["home"],r["away"]))
    exact={}
    for r in clean:
        k=(r["date"],r["league"],r["home"],r["away"])
        if k in exact and exact[k]!=(r["hg"],r["ag"]):
            raise SystemExit("DATA_GATED: conflicting score on exact date/league/team key")
        exact[k]=(r["hg"],r["ag"])
    dedup=[]
    seen=set()
    for r in clean:
        k=(r["date"],r["league"],r["home"],r["away"])
        if k not in seen: dedup.append(r); seen.add(k)
    df=build_point_in_time_rows(dedup)
    if len(df)<3000:
        raise SystemExit(f"DATA_GATED: too few clean historical rows: {len(df)}")

    drop={"date","home","away","home_goals","away_goals","total_goals","result","low_high"}
    X=pd.get_dummies(df.drop(columns=[c for c in drop if c in df]),columns=["league"],dummy_na=True,dtype=float)
    groups=feature_groups(X)
    target_start=args.test_start
    holdout_start=args.holdout_start
    if date.fromisoformat(holdout_start)<=date.fromisoformat(target_start):
        raise SystemExit("HOLDOUT_START must follow TEST_START")

    all_predictions=[]
    # Validation is genuinely weekly expanding-origin: the training cutoff is
    # the start of each validation week and only strictly earlier dates train it.
    validation_weeks=sorted({monday(x) for x in df["date"] if target_start<=x<holdout_start})
    for week in validation_weeks:
        week_end=(date.fromisoformat(week)+timedelta(days=6)).isoformat()
        train_idx=df.index[df["date"]<week].to_numpy()
        test_idx=df.index[(df["date"]>=week)&(df["date"]<=week_end)&
                          (df["date"]>=target_start)&(df["date"]<holdout_start)].to_numpy()
        if len(train_idx)<MIN_TRAIN or len(test_idx)==0: continue
        for variant, cols0 in groups.items():
            cols=[c for c in cols0 if c in X.columns and not X.loc[train_idx,c].isna().all()]
            if not cols: continue
            try:
                lh=fit_predict(X.loc[train_idx,cols],X.loc[test_idx,cols],df.loc[train_idx,"home_goals"].astype(float))
                la=fit_predict(X.loc[train_idx,cols],X.loc[test_idx,cols],df.loc[train_idx,"away_goals"].astype(float))
            except Exception as exc:
                raise SystemExit(f"MODEL_FIT_FAILED validation_week={week} variant={variant}: {exc}")
            for ix,lambda_h,lambda_a in zip(test_idx,lh,la):
                dfr=df.loc[ix]
                dist=scoreline_distribution(lambda_h,lambda_a)
                actual_total=int(dfr["total_goals"])
                actual_outcome={"H":0,"D":1,"A":2}[dfr["result"]]
                row={
                    "variant":variant,"week_start":week,"date":dfr["date"],
                    "league":dfr["league"],"home_team":dfr["home"],"away_team":dfr["away"],
                    "actual_home_goals":int(dfr["home_goals"]),"actual_away_goals":int(dfr["away_goals"]),
                    "actual_total":actual_total,"actual_outcome":actual_outcome,
                    "actual_profile":0 if actual_total<=2 else 1,
                    "training_cutoff_exclusive":week,
                    "training_n":len(train_idx),
                    **dist,
                }
                row["selected_model_version"]="RESEARCH_SCORELINE_POISSON_TEMP_V0.3"
                row["source_sha256"]=source_sha
                all_predictions.append(row)

    # Final holdout is frozen: every fixture from HOLDOUT_START onward is
    # predicted by a model trained strictly before that date. Holdout results
    # never enter another holdout-week model fit.
    holdout_train_idx=df.index[df["date"]<holdout_start].to_numpy()
    holdout_idx=df.index[df["date"]>=holdout_start].to_numpy()
    if len(holdout_train_idx)<MIN_TRAIN or len(holdout_idx)<200:
        raise SystemExit(f"DATA_GATED: insufficient frozen holdout train/test {len(holdout_train_idx)}/{len(holdout_idx)}")
    for variant, cols0 in groups.items():
        cols=[c for c in cols0 if c in X.columns and not X.loc[holdout_train_idx,c].isna().all()]
        if not cols: continue
        try:
            lh=fit_predict(X.loc[holdout_train_idx,cols],X.loc[holdout_idx,cols],df.loc[holdout_train_idx,"home_goals"].astype(float))
            la=fit_predict(X.loc[holdout_train_idx,cols],X.loc[holdout_idx,cols],df.loc[holdout_train_idx,"away_goals"].astype(float))
        except Exception as exc:
            raise SystemExit(f"MODEL_FIT_FAILED frozen_holdout variant={variant}: {exc}")
        for ix,lambda_h,lambda_a in zip(holdout_idx,lh,la):
            dfr=df.loc[ix]
            dist=scoreline_distribution(lambda_h,lambda_a)
            actual_total=int(dfr["total_goals"])
            actual_outcome={"H":0,"D":1,"A":2}[dfr["result"]]
            row={
                "variant":variant,"week_start":monday(dfr["date"]),"date":dfr["date"],
                "league":dfr["league"],"home_team":dfr["home"],"away_team":dfr["away"],
                "actual_home_goals":int(dfr["home_goals"]),"actual_away_goals":int(dfr["away_goals"]),
                "actual_total":actual_total,"actual_outcome":actual_outcome,
                "actual_profile":0 if actual_total<=2 else 1,
                "training_cutoff_exclusive":holdout_start,
                "training_n":len(holdout_train_idx),
                **dist,
            }
            row["selected_model_version"]="RESEARCH_SCORELINE_POISSON_V0.2"
            row["source_sha256"]=source_sha
            all_predictions.append(row)

    if not all_predictions:
        raise SystemExit("DATA_GATED: no walk-forward predictions generated")
    validation={v:[r for r in all_predictions if r["variant"]==v and r["date"]<holdout_start] for v in groups}
    validation_metrics={v:evaluate(rs) for v,rs in validation.items() if rs}
    if "league_baseline" not in validation_metrics:
        raise SystemExit("DATA_GATED: validation period has no league baseline")
    baseline=validation_metrics["league_baseline"]
    def composite(m):
        vals=[]
        for key in ("total_distribution_logloss","one_x_two_logloss","low_high_logloss"):
            b=baseline.get(key); x=m.get(key)
            if b and x is not None: vals.append(x/b)
        return float(np.mean(vals)) if vals else float("inf")
    eligible={v:m for v,m in validation_metrics.items() if m.get("n",0)>=500}
    selected=min(eligible,key=lambda v:(composite(eligible[v]),v))
    holdout={v:[r for r in all_predictions if r["variant"]==v and r["date"]>=holdout_start] for v in groups}
    holdout_metrics={v:evaluate(rs) for v,rs in holdout.items() if rs}
    # Calibrate the selected coherent scoreline distribution using validation only.
    # This one power transform preserves a single joint matrix and all marginal sums.
    selected_validation_raw=[r for r in all_predictions if r["variant"]==selected and r["date"]<holdout_start]
    gamma_candidates=[0.70,0.80,0.90,1.00,1.10,1.20,1.30]
    calibration_grid=[]
    for gamma in gamma_candidates:
        calibrated_rows=[]
        for raw in selected_validation_raw:
            fresh=scoreline_distribution(raw["lambda_home"],raw["lambda_away"],gamma)
            calibrated_rows.append({**raw,**fresh})
        m=evaluate(calibrated_rows)
        objective=float(np.mean([m["total_distribution_logloss"],m["one_x_two_logloss"],m["low_high_logloss"]]))
        calibration_grid.append({"gamma":gamma,"objective_mean_logloss":objective,"metrics":m})
    best_calibration=min(calibration_grid,key=lambda x:(x["objective_mean_logloss"],abs(x["gamma"]-1.0)))
    chosen_gamma=float(best_calibration["gamma"])
    for row in all_predictions:
        if row["variant"]==selected:
            row.update(scoreline_distribution(row["lambda_home"],row["lambda_away"],chosen_gamma))
            row["calibration_gamma"]=chosen_gamma
            row["selected_model_version"]="RESEARCH_SCORELINE_POISSON_TEMP_V0.3"
        else:
            row["calibration_gamma"]=1.0
    validation_calibrated=[r for r in all_predictions if r["variant"]==selected and r["date"]<holdout_start]
    holdout={v:[r for r in all_predictions if r["variant"]==v and r["date"]>=holdout_start] for v in groups}
    holdout_metrics={v:evaluate(rs) for v,rs in holdout.items() if rs}
    if selected not in holdout_metrics or holdout_metrics[selected].get("n",0)<200:
        raise SystemExit("DATA_GATED: selected model has insufficient frozen final holdout sample")
    chosen=[r for r in all_predictions if r["variant"]==selected]

    out=Path(args.out_dir); out.mkdir(parents=True,exist_ok=True)
    # Predictions contain all three mutually consistent distributions per fixture.
    pred_fields=[
        "variant","selected_model_version","calibration_gamma","date","week_start","training_cutoff_exclusive","training_n",
        "league","home_team","away_team","lambda_home","lambda_away","expected_total",
        "modal_total","modal_total_probability","predicted_outcome","outcome_probability",
        "p_home","p_draw","p_away","scoring_profile","scoring_profile_probability",
        "p_low","p_high","actual_home_goals","actual_away_goals","actual_total",
        "actual_outcome","actual_profile","distribution_sum","outcome_sum","profile_sum","source_sha256"
    ]
    with open(out/"weekly_oos_predictions.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=pred_fields);w.writeheader()
        for r in all_predictions:
            w.writerow({k:r.get(k) for k in pred_fields})
    with open(out/"selected_model_holdout_predictions.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=pred_fields);w.writeheader()
        for r in chosen:
            if r["date"]>=holdout_start:w.writerow({k:r.get(k) for k in pred_fields})

    fold_rows=[]; league_rows=[]
    for variant in groups:
        subset=[r for r in all_predictions if r["variant"]==variant]
        for key,field in (("week_start","week_start"),("league","league")):
            vals=sorted({r[field] for r in subset})
            for value in vals:
                group=[r for r in subset if r[field]==value]
                metric=evaluate(group)
                record={"variant":variant,field:value,**metric}
                (fold_rows if key=="week_start" else league_rows).append(record)
    pd.DataFrame(fold_rows).to_csv(out/"metrics_by_week.csv",index=False)
    pd.DataFrame(league_rows).to_csv(out/"metrics_by_league.csv",index=False)

    summary={
        "artifact":"ORACLE_OMI_SIX_FIELD_WALK_FORWARD_V0_2",
        "status":"RESEARCH_ONLY_NOT_PROMOTED",
        "model_version":"RESEARCH_SCORELINE_POISSON_TEMP_V0.3",
        "source_path":str(args.matches),"source_sha256":source_sha,
        "source_rows":len(raw_rows),"clean_unique_matches":len(df),
        "exclusions":exclusions,"duplicate_rows_removed":len(clean)-len(dedup),
        "date_range":{"start":str(df.date.min()),"end":str(df.date.max())},
        "league_codes":sorted(df.league.unique().tolist()),
        "league_count":int(df.league.nunique()),
        "test_start":target_start,"validation_end":(date.fromisoformat(holdout_start)-timedelta(days=1)).isoformat(),
        "untouched_holdout_start":holdout_start,"weekly_validation_folds":len(validation_weeks),
        "frozen_holdout_training_cutoff_exclusive":holdout_start,"frozen_holdout_training_n":len(holdout_train_idx),
        "strict_prior_date_features":True,"same_date_batching":True,
        "random_split":False,"fuzzy_matching":False,"post_kickoff_features":False,
        "bookmaker_odds_used":False,"historical_xg_used":False,
        "variant_validation_metrics":validation_metrics,
        "variant_holdout_metrics":holdout_metrics,
        "selection_rule":"Choose one coherent scoreline model on validation only using mean relative log-loss across total-goals distribution, 1X2 and LOW/HIGH; evaluate the chosen model on the later holdout.",
        "selected_variant":selected,
        "selected_validation_composite":composite(validation_metrics[selected]),
        "calibration_method":"JOINT_SCORELINE_POWER_TEMPERATURE",
        "calibration_training_period_end_exclusive":holdout_start,
        "calibration_validation_n":len(selected_validation_raw),
        "calibration_grid":calibration_grid,
        "selected_calibration_gamma":chosen_gamma,
        "selected_validation_metrics_after_calibration":evaluate(validation_calibrated),
        "selected_holdout_metrics":holdout_metrics[selected],
        "six_fields":{
            "JI":"modal exact total-goals count",
            "JJ":"probability of JI",
            "JK":"HOME_WIN/DRAW/AWAY_WIN argmax from scoreline matrix",
            "JL":"selected 1X2 probability",
            "JM":"LOW for 0-2, HIGH for 3+",
            "JN":"selected LOW/HIGH probability",
        },
        "probability_reconciliation":"Total-goals mass, 1X2 mass, and LOW/HIGH mass are derived from the same normalized independent-Poisson scoreline matrix.",
        "limitations":[
            "Historical archive is 30 league codes, not the complete live 50-league universe.",
            "Historic xG is not included because timestamped pre-match xG is not in the recovered historical archive.",
            "Historic bookmaker odds are excluded because admissible point-in-time quote timestamps were not established.",
            "Historical reconstructed research predictions are not historic Oracle V1.6 forecasts.",
            "Probabilities are not historical accuracy; read the out-of-sample hit rates and calibration metrics separately.",
            "Joint scoreline power-temperature calibration is fit only on the pre-holdout validation predictions; the final holdout remains frozen and is never used to fit calibration.",
        ],
        "production_model_changed":False,"canonical_workbook_written":False,
        "production_certified":False,"betting_eligible":False,
    }
    (out/"walk_forward_summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({
        "status":summary["status"],"source_rows":summary["source_rows"],
        "clean_unique_matches":summary["clean_unique_matches"],"league_count":summary["league_count"],
        "weekly_folds":summary["weekly_validation_folds"],"selected_variant":selected,
        "validation":validation_metrics[selected],"untouched_holdout":holdout_metrics[selected],
        "out_dir":str(out)
    },indent=2,allow_nan=False))

if __name__=="__main__":
    main()
