#!/usr/bin/env python3
"""Build an OMI challenger with separate total-goal and outcome-split evidence.

Total-goal probabilities are taken from the recent-form + venue model.
H2H is used only for conditional home-goals allocation at a fixed match total.
A single joint scoreline matrix produces all six requested outputs.
Research-only; never modifies Oracle V1.6 or the canonical workbook.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binom, binomtest, poisson

KEY = ["date","league","home_team","away_team","actual_home_goals","actual_away_goals"]
VAR_TOTAL = "recent_plus_venue"
VAR_DIRECTION = "recent_venue_h2h"
VARIANT = "recent_venue_total_split_h2h"
VERSION = "RESEARCH_SCORELINE_SPLIT_V0.4"
MAX_GOALS = 20
K = np.arange(2*MAX_GOALS+1)
_SCORE_INDEX = np.add.outer(np.arange(MAX_GOALS+1), np.arange(MAX_GOALS+1)).ravel()

def scoreline_matrix(total_lambda, home_share, gamma_split=1.0):
    """Return a normalized 21x21 scoreline matrix preserving P(total goals)."""
    lam = max(0.05, min(11.0, float(total_lambda)))
    share = min(0.99999, max(0.00001, float(home_share)))
    total = poisson.pmf(K, lam).astype(float)
    total[-1] += max(0.0, 1.0-total.sum())
    total = np.maximum(total, 0.0)
    total /= total.sum()
    matrix = np.zeros((MAX_GOALS+1, MAX_GOALS+1), dtype=float)
    for t, pt in enumerate(total):
        hmin=max(0,t-MAX_GOALS); hmax=min(MAX_GOALS,t)
        hs=np.arange(hmin,hmax+1)
        weights=binom.pmf(hs,t,share).astype(float)
        if gamma_split != 1.0:
            weights=np.power(np.maximum(weights,1e-300),float(gamma_split))
        weights /= weights.sum()
        matrix[hs, t-hs] = pt*weights
    if not np.isfinite(matrix).all() or abs(float(matrix.sum())-1.0)>1e-10:
        raise ValueError("SCORELINE_MATRIX_NOT_NORMALIZED")
    return matrix

def summarize_matrix(matrix):
    # Vectorised marginalisation avoids 441 Python-level cell operations per fixture.
    total=np.bincount(_SCORE_INDEX,weights=matrix.ravel(),minlength=len(K)).astype(float)
    one=np.array([
        np.tril(matrix,k=-1).sum(),
        np.trace(matrix),
        np.triu(matrix,k=1).sum(),
    ],dtype=float)
    low=float(total[:3].sum())
    high=max(0.0,1.0-low)
    mode=int(np.argmax(total))
    outcome=int(np.argmax(one))
    profile=0 if low>=high else 1
    return {
        "lambda_home":None,"lambda_away":None,
        "expected_total":float(np.dot(K,total)),
        "total_distribution":total,
        "modal_total":mode,
        "modal_total_probability":float(total[mode]),
        "p_home":float(one[0]),"p_draw":float(one[1]),"p_away":float(one[2]),
        "predicted_outcome":("HOME_WIN","DRAW","AWAY_WIN")[outcome],
        "outcome_index":outcome,"outcome_probability":float(one[outcome]),
        "p_low":low,"p_high":high,
        "scoring_profile":("LOW","HIGH")[profile],
        "scoring_profile_index":profile,
        "scoring_profile_probability":max(low,high),
        "distribution_sum":float(total.sum()),
        "outcome_sum":float(one.sum()),
        "profile_sum":float(low+high),
    }

def evaluate(rows):
    if not rows: return {"n":0}
    n=len(rows)
    at=np.array([r["actual_total"] for r in rows],dtype=int)
    ah=np.array([r["actual_home_goals"] for r in rows],dtype=int)
    aa=np.array([r["actual_away_goals"] for r in rows],dtype=int)
    ao=np.where(ah>aa,0,np.where(ah==aa,1,2))
    ap=(at>2).astype(int)
    totals=np.array([r["total_distribution"] for r in rows],dtype=float)
    ones=np.array([[r["p_home"],r["p_draw"],r["p_away"]] for r in rows],dtype=float)
    low=np.array([r["p_low"] for r in rows],dtype=float)
    high=np.array([r["p_high"] for r in rows],dtype=float)
    modes=np.array([r["modal_total"] for r in rows],dtype=int)
    exp=np.array([r["expected_total"] for r in rows],dtype=float)
    prof=np.array([r["scoring_profile_index"] for r in rows],dtype=int)
    pred=ones.argmax(axis=1)
    true1=ones[np.arange(n),ao]
    targp=np.where(ap==0,low,high)
    selp=np.where(prof==0,low,high)
    profile_hit=(prof==ap)
    cdf=np.cumsum(totals,axis=1)
    obs=(at[:,None]<=K[None,:]).astype(float)
    rps=((cdf-obs)**2).mean(axis=1)
    recalls=[]
    for c in range(3):
        mask=ao==c
        if mask.any(): recalls.append(float((pred[mask]==c).mean()))
    ece=0.0
    for b in range(10):
        mask=(selp>=b/10)&(selp<((b+1)/10 if b<9 else 1.000001))
        if mask.any(): ece += float(mask.mean())*abs(float(profile_hit[mask].mean())-float(selp[mask].mean()))
    p_modal=totals[np.arange(n),np.minimum(at,len(K)-1)]
    return {
        "n":n,
        "exact_modal_total_hit_pct":100.0*float((modes==at).mean()),
        "expected_total_goals_mae":float(np.abs(exp-at).mean()),
        "expected_total_goals_rmse":float(np.sqrt(((exp-at)**2).mean())),
        "total_distribution_logloss":float(-np.log(np.clip(p_modal,1e-15,1)).mean()),
        "total_ranked_probability_score":float(rps.mean()),
        "one_x_two_accuracy_pct":100.0*float((pred==ao).mean()),
        "one_x_two_balanced_accuracy_pct":100.0*float(np.mean(recalls)),
        "one_x_two_multiclass_brier":float(((ones-np.eye(3)[ao])**2).sum(axis=1).mean()),
        "one_x_two_logloss":float(-np.log(np.clip(true1,1e-15,1)).mean()),
        "low_high_accuracy_pct":100.0*float(profile_hit.mean()),
        "low_high_brier":float(((high-ap)**2).mean()),
        "low_high_logloss":float(-np.log(np.clip(targp,1e-15,1)).mean()),
        "low_high_ece":float(ece),
        "probability_mass_min":float(min(min(r["distribution_sum"],r["outcome_sum"],r["profile_sum"]) for r in rows)),
        "probability_mass_max":float(max(max(r["distribution_sum"],r["outcome_sum"],r["profile_sum"]) for r in rows)),
    }

def to_records(frame, gamma_split):
    out=[]
    for r in frame.itertuples(index=False):
        total_lam=float(r.base_lh+r.base_la)
        home_share=float(r.h2h_lh/(r.h2h_lh+r.h2h_la))
        matrix=scoreline_matrix(total_lam,home_share,gamma_split)
        s=summarize_matrix(matrix)
        total_json=json.dumps(np.round(s["total_distribution"],14).tolist(),separators=(",",":"))
        matrix_hash=hashlib.sha256(np.round(matrix,14).astype("<f8").tobytes()).hexdigest()
        actual_h=int(r.actual_home_goals); actual_a=int(r.actual_away_goals)
        actual_total=actual_h+actual_a
        actual_outcome=0 if actual_h>actual_a else 1 if actual_h==actual_a else 2
        actual_profile=0 if actual_total<=2 else 1
        rec={
            "variant":VARIANT,"selected_model_version":VERSION,
            "calibration_gamma_total":1.0,"calibration_gamma_split":float(gamma_split),
            "date":r.date,"week_start":r.week_start,
            "training_cutoff_exclusive":r.training_cutoff_exclusive,"training_n":int(r.training_n),
            "league":r.league,"home_team":r.home_team,"away_team":r.away_team,
            "actual_home_goals":actual_h,"actual_away_goals":actual_a,
            "actual_total":actual_total,
            "actual_outcome":actual_outcome,"actual_profile":actual_profile,
            "lambda_home":total_lam*home_share,"lambda_away":total_lam*(1-home_share),
            "lambda_total":total_lam,"direction_home_share":home_share,
            "total_lambda_source_variant":VAR_TOTAL,"direction_source_variant":VAR_DIRECTION,
            "expected_total":s["expected_total"],
            "total_distribution":s["total_distribution"].astype(float).tolist(),
            "total_distribution_json":total_json,
            "modal_total":s["modal_total"],"modal_total_probability":s["modal_total_probability"],
            "predicted_outcome":s["predicted_outcome"],"outcome_probability":s["outcome_probability"],
            "p_home":s["p_home"],"p_draw":s["p_draw"],"p_away":s["p_away"],
            "scoring_profile":s["scoring_profile"],"scoring_profile_index":s["scoring_profile_index"],"scoring_profile_probability":s["scoring_profile_probability"],
            "p_low":s["p_low"],"p_high":s["p_high"],
            "research_predicted_total_goals":s["modal_total"],
            "research_total_goals_probability_pct":100*s["modal_total_probability"],
            "research_predicted_match_outcome":s["predicted_outcome"],
            "research_match_outcome_probability_pct":100*s["outcome_probability"],
            "research_scoring_profile":s["scoring_profile"],
            "research_scoring_profile_probability_pct":100*s["scoring_profile_probability"],
            "distribution_sum":s["distribution_sum"],"outcome_sum":s["outcome_sum"],"profile_sum":s["profile_sum"],
            "scoreline_matrix_sha256":matrix_hash,"source_sha256":r.source_sha256,
        }
        out.append(rec)
    return out

def make_variant(df):
    base=df[df.variant==VAR_TOTAL].copy()
    direction=df[df.variant==VAR_DIRECTION].copy()
    if base.empty or direction.empty:
        raise SystemExit("SPLIT_CHALLENGER_SOURCE_VARIANTS_MISSING")
    if base.duplicated(KEY).any() or direction.duplicated(KEY).any():
        raise SystemExit("SPLIT_CHALLENGER_DUPLICATE_SOURCE_KEYS")
    left=base[KEY+["week_start","training_cutoff_exclusive","training_n","source_sha256","lambda_home","lambda_away"]].rename(columns={"lambda_home":"base_lh","lambda_away":"base_la"})
    right=direction[KEY+["lambda_home","lambda_away"]].rename(columns={"lambda_home":"h2h_lh","lambda_away":"h2h_la"})
    merged=left.merge(right,on=KEY,how="outer",validate="one_to_one",indicator=True)
    if not (merged._merge=="both").all():
        raise SystemExit("SPLIT_CHALLENGER_FIXTURE_ID_PARITY_FAILED")
    merged=merged.drop(columns="_merge")
    return merged

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--results-dir",required=True)
    args=ap.parse_args()
    out=Path(args.results_dir)
    pred_path=out/"weekly_oos_predictions.csv"
    summary_path=out/"walk_forward_summary.json"
    df=pd.read_csv(pred_path)
    summary=json.loads(summary_path.read_text(encoding="utf-8"))
    merged=make_variant(df)
    holdout_start=summary["untouched_holdout_start"]
    val=merged[merged.date<holdout_start].reset_index(drop=True)
    hold=merged[merged.date>=holdout_start].reset_index(drop=True)
    if len(val)<1000 or len(hold)<200:
        raise SystemExit("SPLIT_CHALLENGER_INSUFFICIENT_VALIDATION_OR_HOLDOUT")
    # Calibrate only the conditional allocation P(home goals | total goals).
    # Total-goal distribution is left on the recent+venue Poisson intensity.
    gamma_grid=[]
    for gamma in np.round(np.arange(0.8,2.01,0.1),2):
        records=to_records(val,float(gamma))
        metrics=evaluate(records)
        gamma_grid.append({"gamma_split":float(gamma),"one_x_two_logloss":metrics["one_x_two_logloss"],"one_x_two_brier":metrics["one_x_two_multiclass_brier"],"one_x_two_accuracy_pct":metrics["one_x_two_accuracy_pct"],"metrics":metrics})
    best=min(gamma_grid,key=lambda r:(r["one_x_two_logloss"],abs(r["gamma_split"]-1.0)))
    gamma_split=float(best["gamma_split"])
    val_records=to_records(val,gamma_split)
    hold_records=to_records(hold,gamma_split)
    val_metrics=evaluate(val_records)
    hold_metrics=evaluate(hold_records)
    # Choose among the existing best V0.3 candidate and the split-preserving candidate
    # using a three-market validation composite only.
    base_selected=summary["selected_variant"]
    base_val=summary["selected_validation_metrics_after_calibration"]
    def composite(m):
        b=summary["variant_validation_metrics"]["league_baseline"]
        return float(np.mean([m["total_distribution_logloss"]/b["total_distribution_logloss"],m["one_x_two_logloss"]/b["one_x_two_logloss"],m["low_high_logloss"]/b["low_high_logloss"]]))
    split_score=composite(val_metrics)
    base_score=composite(base_val)
    chosen_split=split_score<base_score
    # A/B model candidate is admitted as the research challenger only if validation
    # supports it; final holdout is never used to choose between the candidates.
    selected=VARIANT if chosen_split else base_selected
    if chosen_split:
        synth=pd.DataFrame(val_records+hold_records)
        df=pd.concat([df,synth],ignore_index=True,sort=False)
        summary["variant_validation_metrics"][VARIANT]=val_metrics
        summary["variant_holdout_metrics"][VARIANT]=hold_metrics
        summary["selected_variant"]=VARIANT
        summary["model_version"]=VERSION
        summary["artifact"]="ORACLE_OMI_SIX_FIELD_SPLIT_PRESERVING_V0_4"
        summary["selected_validation_composite"]=split_score
        summary["previous_v0_3_selected_variant"]=base_selected
        summary["previous_v0_3_validation_composite"]=base_score
        summary["selected_validation_metrics_after_calibration"]=val_metrics
        summary["selected_holdout_metrics"]=hold_metrics
        summary["calibration_method"]="CONDITIONAL_SCORELINE_SPLIT_POWER"
        summary["calibration_training_period_end_exclusive"]=holdout_start
        summary["calibration_validation_n"]=len(val_records)
        summary["selected_calibration_gamma_total"]=1.0
        summary["selected_calibration_gamma_split"]=gamma_split
        summary["calibration_grid_split"]=gamma_grid
        summary["total_distribution_source"]="recent_plus_venue Poisson total intensity; no total-temperature adjustment"
        summary["directional_allocation_source"]="recent_venue_h2h model home/away intensity ratio, applied conditionally within each exact total"
        summary["selection_rule"]="Select using validation-only mean relative log loss across total-goals, 1X2 and LOW/HIGH. Hybrid challenger preserves the recent+venue total-goals distribution, allocates each exact total across scorelines using the H2H directional home-share, and selects conditional split temperature using validation-only 1X2 log loss."
        summary["probability_reconciliation"]="One joint scoreline matrix: total mass from recent+venue Poisson, conditional scoreline allocation from H2H home-share; sum to 1, 1X2 and LOW/HIGH are exact marginals."
        summary["six_fields"]={
            "JI":"modal exact total-goals count from recent+venue total distribution",
            "JJ":"probability assigned to JI from same matrix",
            "JK":"HOME_WIN/DRAW/AWAY_WIN argmax from joint scoreline matrix",
            "JL":"selected 1X2 probability from same matrix",
            "JM":"LOW for 0-2, HIGH for 3+ from same total distribution",
            "JN":"selected LOW/HIGH probability from same matrix",
        }
        summary["research_source_admission"]="NOT_ADMITTED: source trust policy is draft; no live CURRENT numeric sidecar is emitted"
        summary["current_workbook_admission"]="UNAVAILABLE_UNTIL_INDEPENDENT_RESULT_SOURCE_APPROVAL_AND_CURRENT_COHORT_SIDECAR"
        # Selected holdout artifact becomes the composite forecast ledger.
        selected_holdout=pd.DataFrame([r for r in hold_records])
        selected_holdout.to_csv(out/"selected_model_holdout_predictions.csv",index=False)
        # Preserve all forecasts and add the hybrid variant rows.
        df.to_csv(pred_path,index=False)
        # Update per-week/per-league metric artifacts for the new variant.
        folds=[];leagues=[]
        for field,target in (("week_start",folds),("league",leagues)):
            for label,group in pd.DataFrame(val_records+hold_records).groupby(field):
                target.append({"variant":VARIANT,field:label,**evaluate(group.to_dict("records"))})
        old_week=pd.read_csv(out/"metrics_by_week.csv")
        old_league=pd.read_csv(out/"metrics_by_league.csv")
        pd.concat([old_week,pd.DataFrame(folds)],ignore_index=True).to_csv(out/"metrics_by_week.csv",index=False)
        pd.concat([old_league,pd.DataFrame(leagues)],ignore_index=True).to_csv(out/"metrics_by_league.csv",index=False)
        # A release JSON is audit metadata only; numeric current sidecar is deliberately absent.
        release={
            "model_version":VERSION,"status":"RESEARCH_ONLY_NOT_PROMOTED",
            "selected_variant":VARIANT,"validation_only_split_gamma":gamma_split,
            "validation_n":len(val_records),"frozen_holdout_n":len(hold_records),
            "frozen_holdout_training_cutoff_exclusive":holdout_start,
            "validation_metrics":val_metrics,"frozen_holdout_metrics":hold_metrics,
            "total_distribution_source":"recent_plus_venue",
            "directional_split_source":"recent_venue_h2h",
            "total_distribution_calibration":"NONE",
            "split_calibration":"Conditional power temperature selected on validation 1X2 log loss only",
            "probability_mass_max_deviation":max(abs(r["distribution_sum"]-1) for r in val_records+hold_records),
            "source_trust":"DRAFT_POLICY_NOT_INDEPENDENTLY_APPROVED",
            "current_numeric_sidecar_created":False,"production_certified":False,"betting_eligible":False,
        }
        (out/"model_release_v0_4.json").write_text(json.dumps(release,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    summary["split_preserving_challenger"]={
        "selected_for_research":chosen_split,"candidate_variant":VARIANT,
        "validation_composite":split_score,"previous_model_validation_composite":base_score,
        "validation_metrics":val_metrics,"frozen_holdout_metrics":hold_metrics,
        "gamma_split_selected_on_validation":gamma_split,
        "gamma_total":1.0,
    }
    summary_path.write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({
        "status":"RESEARCH_ONLY_NOT_PROMOTED","candidate_selected_by_validation":chosen_split,
        "selected_variant":summary.get("selected_variant"),"gamma_split":gamma_split,
        "validation":val_metrics,"frozen_holdout":hold_metrics,
        "source_trust":summary.get("research_source_admission","DRAFT_POLICY_NOT_INDEPENDENTLY_APPROVED"),
        "current_numeric_sidecar_created":False,
    },indent=2,allow_nan=False))

if __name__=="__main__":
    main()
