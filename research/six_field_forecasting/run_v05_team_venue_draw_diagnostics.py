#!/usr/bin/env python3
"""V0.5 draw/venue diagnostics for selected split-preserving OOS forecasts.

Dixon-Coles low-score dependence changes only 1X2 marginals. The saved
total-goals PMF remains untouched; LOW/HIGH remains derived from that PMF.
Team/venue flags are review candidates, never automatic exclusions.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binom

MAX_GOALS=20

def metrics(y,p):
    pred=p.argmax(axis=1);hit=pred==y
    recalls=[]
    for c in range(3):
        m=y==c
        if m.any():recalls.append(float((pred[m]==c).mean()))
    draw=y==1;pdra=pred==1
    return {
      "n":int(len(y)),
      "accuracy_pct":100*float(hit.mean()),
      "balanced_accuracy_pct":100*float(np.mean(recalls)),
      "logloss":float(-np.log(np.clip(p[np.arange(len(y)),y],1e-12,1)).mean()),
      "multiclass_brier":float(((p-np.eye(3)[y])**2).sum(axis=1).mean()),
      "draw_actual_n":int(draw.sum()),
      "draw_predicted_n":int(pdra.sum()),
      "draw_recall_pct":100*float((pdra&draw).sum()/max(1,draw.sum())),
      "draw_precision_pct":100*float((pdra&draw).sum()/max(1,pdra.sum())),
    }

def softmax_draw_bias(p,b):
    z=np.log(np.clip(p,1e-12,1));z[:,1]+=b;z-=z.max(axis=1,keepdims=True)
    q=np.exp(z);return q/q.sum(axis=1,keepdims=True)

def wilson(h,n):
    if n<=0:return [None,None]
    z=1.96;p=h/n;d=1+z*z/n;c=(p+z*z/(2*n))/d
    x=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [100*(c-x),100*(c+x)]

def main():
    root=Path("research/six_field_forecasting/results")
    df=pd.read_csv(root/"weekly_oos_predictions.csv",low_memory=False)
    df=df[df.variant.eq("recent_venue_total_split_h2h")].copy().reset_index(drop=True)
    if len(df)<8000:raise SystemExit("V05_DIAGNOSTICS_INSUFFICIENT_SELECTED_SPLIT_ROWS")
    df["date"]=pd.to_datetime(df.date)
    val=(df.date<pd.Timestamp("2026-04-01")).to_numpy();hold=~val
    y=df.actual_outcome.astype(int).to_numpy()
    base=df[["p_home","p_draw","p_away"]].to_numpy(float)

    bias_grid=[]
    for b in np.round(np.arange(-.5,1.501,.025),3):
        mv=metrics(y[val],softmax_draw_bias(base[val],float(b)))
        bias_grid.append({"draw_logit_bias":float(b),**mv})
    best_ll=min(bias_grid,key=lambda x:x["logloss"])
    best_acc=max(bias_grid,key=lambda x:(x["accuracy_pct"],x["balanced_accuracy_pct"]))
    bias_ll=float(best_ll["draw_logit_bias"]);bias_acc=float(best_acc["draw_logit_bias"])

    # Reconstruct conditional scoreline matrix from the exact archived total PMF
    # and split share, then apply Dixon-Coles tau to 0-0, 0-1, 1-0, 1-1 only.
    distributions=np.vstack([np.asarray(json.loads(s),dtype=float) for s in df.total_distribution_json])
    share=df.direction_home_share.to_numpy(float)
    gamma=df.calibration_gamma_split.to_numpy(float)
    lam_h=df.lambda_home.to_numpy(float);lam_a=df.lambda_away.to_numpy(float)
    n=len(df);M=np.zeros((n,MAX_GOALS+1,MAX_GOALS+1),dtype=float)
    for total in range(2*MAX_GOALS+1):
        hs=np.arange(max(0,total-MAX_GOALS),min(MAX_GOALS,total)+1)
        if not len(hs):continue
        weights=binom.pmf(hs[None,:],total,share[:,None])
        if np.any(gamma!=1.0):weights=np.power(np.maximum(weights,1e-300),gamma[:,None])
        weights/=weights.sum(axis=1,keepdims=True)
        for j,h in enumerate(hs):M[:,h,total-h]=distributions[:,total]*weights[:,j]

    rho_grid=[];rho_probs={}
    for rho in np.round(np.arange(-.18,.181,.01),3):
        tau00=1-lam_h*lam_a*rho;tau01=1+lam_h*rho
        tau10=1+lam_a*rho;tau11=1-rho
        if min(tau00.min(),tau01.min(),tau10.min(),tau11.min())<=0:continue
        mat=M.copy()
        mat[:,0,0]*=tau00;mat[:,0,1]*=tau01
        mat[:,1,0]*=tau10;mat[:,1,1]*=tau11
        mat/=mat.sum(axis=(1,2),keepdims=True)
        ph=np.tril(mat,-1).sum(axis=(1,2))
        pdraw=mat[:,np.arange(MAX_GOALS+1),np.arange(MAX_GOALS+1)].sum(axis=1)
        pa=np.triu(mat,1).sum(axis=(1,2))
        q=np.column_stack([ph,pdraw,pa]);rho_probs[float(rho)]=q
        rho_grid.append({"rho":float(rho),"validation":metrics(y[val],q[val]),"holdout":metrics(y[hold],q[hold])})
    best_rho=min(rho_grid,key=lambda x:x["validation"]["logloss"])
    qdc=rho_probs[float(best_rho["rho"])]
    if not np.allclose(distributions.sum(axis=1),1.0,atol=1e-9):raise SystemExit("TOTAL_PMF_MASS_NOT_CONSERVED")
    dc_mass=np.sum(qdc,axis=1)
    if not np.allclose(dc_mass,1.0,atol=1e-9):raise SystemExit("DC_1X2_MASS_NOT_CONSERVED")

    # Reliability diagnostics by league/team/home-away role. All windows are
    # strict forecast-time periods: earlier validation, later validation, holdout.
    d=df.copy()
    d["pred_idx"]=base.argmax(axis=1);d["hit"]=(d.pred_idx==y).astype(int)
    d["period"]=np.select(
      [d.date<pd.Timestamp("2026-01-01"),d.date<pd.Timestamp("2026-04-01")],
      ["V1_2025JUN_DEC","V2_2026JAN_MAR"],default="HOLDOUT_2026APR_SEP")
    team_rows=[]
    for role,team_col,gf_exp,ga_exp,gf_act,ga_act in [
      ("HOME","home_team","lambda_home","lambda_away","actual_home_goals","actual_away_goals"),
      ("AWAY","away_team","lambda_away","lambda_home","actual_away_goals","actual_home_goals")]:
        for (league,team),g in d.groupby(["league",team_col]):
            row={"league":league,"team":team,"venue_role":role}
            for period in ["V1_2025JUN_DEC","V2_2026JAN_MAR","HOLDOUT_2026APR_SEP"]:
                z=g[g.period.eq(period)];m=len(z);row[period+"_n"]=m
                if m:
                    row[period+"_1x2_accuracy_pct"]=100*float(z.hit.mean())
                    row[period+"_GF_MAE"]=float(np.abs(z[gf_exp]-z[gf_act]).mean())
                    row[period+"_GF_signed_error"]=float((z[gf_act]-z[gf_exp]).mean())
                    row[period+"_GA_MAE"]=float(np.abs(z[ga_exp]-z[ga_act]).mean())
                    row[period+"_GA_signed_error"]=float((z[ga_act]-z[ga_exp]).mean())
            n2=row.get("V2_2026JAN_MAR_n",0);nh=row.get("HOLDOUT_2026APR_SEP_n",0)
            row["review_flag"]="INSUFFICIENT_SAMPLE"
            if n2>=5 and nh>=8:
                gf1=row.get("V2_2026JAN_MAR_GF_signed_error",0);gf2=row.get("HOLDOUT_2026APR_SEP_GF_signed_error",0)
                ga1=row.get("V2_2026JAN_MAR_GA_signed_error",0);ga2=row.get("HOLDOUT_2026APR_SEP_GA_signed_error",0)
                a1=row.get("V2_2026JAN_MAR_1x2_accuracy_pct",0);a2=row.get("HOLDOUT_2026APR_SEP_1x2_accuracy_pct",0)
                persistent=(np.sign(gf1)==np.sign(gf2) and abs(gf1)>=.4 and abs(gf2)>=.4) or (np.sign(ga1)==np.sign(ga2) and abs(ga1)>=.4 and abs(ga2)>=.4) or (a1-a2>=20)
                row["review_flag"]="REVIEW_PERSISTENT_MISMATCH" if persistent else "NO_REPEATABLE_SIGNAL"
            team_rows.append(row)
    team_df=pd.DataFrame(team_rows)
    team_df.to_csv(root/"v05_team_venue_residual_diagnostics.csv",index=False)

    # Holdout confidence/coverage curves: diagnostics, not a fitted claim of 90%.
    hold_rows=[]
    prof_conf=df.scoring_profile_probability.to_numpy(float)
    prof_pred=df.scoring_profile_index.to_numpy(int);prof_true=df.actual_profile.to_numpy(int)
    total_conf=df.modal_total_probability.to_numpy(float)
    total_pred=df.modal_total.to_numpy(int);total_true=df.actual_total.to_numpy(int)
    outcome_conf=base.max(axis=1)
    outcome_pred=base.argmax(axis=1)
    for market,confidence,pred,truth,thresholds in [
      ("1X2",outcome_conf,outcome_pred,y,np.round(np.arange(.35,.901,.025),3)),
      ("LOW_HIGH",prof_conf,prof_pred,prof_true,np.round(np.arange(.50,.851,.025),3)),
      ("EXACT_TOTAL",total_conf,total_pred,total_true,np.round(np.arange(.20,.551,.025),3))]:
        for th in thresholds:
            m=hold&(confidence>=th)
            if m.any():
                hit=int((pred[m]==truth[m]).sum());nn=int(m.sum())
                hold_rows.append({"market":market,"confidence_threshold":float(th),"n":nn,
                  "coverage_pct":100*nn/int(hold.sum()),"accuracy_pct":100*hit/nn,
                  "accuracy_95ci_pct":wilson(hit,nn)})
    pd.DataFrame(hold_rows).to_csv(root/"v05_market_confidence_coverage.csv",index=False)

    # Team role flags are a prioritised review list only; no exclusions are applied.
    report={
      "model":"recent_venue_total_split_h2h",
      "validation_period":[str(d.loc[val,"date"].min().date()),str(d.loc[val,"date"].max().date())],
      "holdout_period":[str(d.loc[hold,"date"].min().date()),str(d.loc[hold,"date"].max().date())],
      "n_validation":int(val.sum()),"n_holdout":int(hold.sum()),
      "base_1x2":{"validation":metrics(y[val],base[val]),"holdout":metrics(y[hold],base[hold])},
      "draw_bias":{"best_validation_logloss_bias":bias_ll,
        "validation_logloss_selected":metrics(y[val],softmax_draw_bias(base[val],bias_ll)),
        "holdout_logloss_selected":metrics(y[hold],softmax_draw_bias(base[hold],bias_ll)),
        "best_validation_accuracy_bias":bias_acc,
        "validation_accuracy_selected":metrics(y[val],softmax_draw_bias(base[val],bias_acc)),
        "holdout_accuracy_selected":metrics(y[hold],softmax_draw_bias(base[hold],bias_acc)),
        "grid":bias_grid},
      "dixon_coles":{"rho_selected_by_validation_logloss":best_rho["rho"],
        "validation":best_rho["validation"],"holdout":best_rho["holdout"],"grid":rho_grid,
        "total_goals_distribution_unchanged":True,"probability_mass_check_max_abs_error":float(np.max(np.abs(dc_mass-1)))},
      "team_venue_review":{"rows":len(team_df),
        "persistent_mismatch_review_n":int((team_df.review_flag=="REVIEW_PERSISTENT_MISMATCH").sum()),
        "insufficient_sample_n":int((team_df.review_flag=="INSUFFICIENT_SAMPLE").sum()),
        "automatic_exclusions_applied":0},
      "exclusions":{"invalid_result_rows":"already removed by source-cleaning rules","team_exclusions":"none; candidates require repeated time-window evidence","venue_exclusions":"none; home/away venue residuals tracked separately","league_exclusions":"none; n and confidence intervals to be evaluated across more windows"},
      "research_status":"RESEARCH_ONLY_NOT_PROMOTED",
      "limitations":["recovered historical result source is not independently approved under trust policy",
        "historical odds timestamps are not certified as strictly pre-kickoff",
        "team/venue mismatch flags are not causal and do not establish that the team should be excluded"]
    }
    (root/"v05_team_venue_draw_diagnostics.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"status":report["research_status"],"base_1x2":report["base_1x2"],
      "draw_bias_holdout":report["draw_bias"]["holdout_logloss_selected"],
      "dixon_coles":report["dixon_coles"],
      "team_venue_review":report["team_venue_review"],
      "confidence_coverage_rows":len(hold_rows)},indent=2,allow_nan=False))

if __name__=="__main__":main()
