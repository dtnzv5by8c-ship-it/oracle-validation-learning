#!/usr/bin/env python3
"""Independent 1X2 classifier and odds-feature blend experiment.

Uses point-in-time historical team, venue, league and H2H features. Bookmaker
probabilities are a separately labelled exploratory input because odds snapshot
timestamps are not independently proven pre-kickoff in the recovered archive.
No writes to production or the canonical workbook.
"""
from __future__ import annotations
import argparse, importlib.util, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MOD_PATH=Path("research/six_field_forecasting/run_omi_six_field_walkforward.py")
SPEC=importlib.util.spec_from_file_location("oracle_walkforward",MOD_PATH)
MOD=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MOD)
KEY=["date","league","home","away"]
ODDS=["b365_home","b365_draw","b365_away"]
LABELS=["HOME_WIN","DRAW","AWAY_WIN"]

def metrics(y,p):
    y=np.asarray(y,dtype=int);p=np.asarray(p,dtype=float)
    p=np.clip(p,1e-12,1);p/=p.sum(axis=1,keepdims=True)
    pred=p.argmax(axis=1);hit=pred==y;recalls=[]
    for c in range(3):
        m=y==c
        if m.any():recalls.append(float((pred[m]==c).mean()))
    draw=y==1;pdra=pred==1
    return {
      "n":int(len(y)),"accuracy_pct":100*float(hit.mean()),
      "accuracy_95ci_pct":MOD.wilson(float(hit.mean()),len(y)),
      "balanced_accuracy_pct":100*float(np.mean(recalls)),
      "logloss":float(-np.log(p[np.arange(len(y)),y]).mean()),
      "brier":float(((p-np.eye(3)[y])**2).sum(axis=1).mean()),
      "draw_actual_n":int(draw.sum()),"draw_predicted_n":int(pdra.sum()),
      "draw_recall_pct":100*float((pdra&draw).sum()/max(1,draw.sum())),
      "draw_precision_pct":100*float((pdra&draw).sum()/max(1,pdra.sum())),
      "home_recall_pct":100*float((pred[y==0]==0).mean()) if (y==0).any() else None,
      "away_recall_pct":100*float((pred[y==2]==2).mean()) if (y==2).any() else None
    }

def align_proba(model,X):
    raw=model.predict_proba(X)
    out=np.zeros((len(X),3),dtype=float)
    for j,c in enumerate(model.classes_):out[:,int(c)]=raw[:,j]
    out=np.clip(out,1e-12,1);out/=out.sum(axis=1,keepdims=True)
    return out

def implied(row):
    odds=np.array([row.b365_home,row.b365_draw,row.b365_away],dtype=float)
    if not np.isfinite(odds).all() or (odds<=1.01).any():return None
    inv=1/odds
    return inv/inv.sum()

def make_model(name):
    if name.startswith("LOGISTIC"):
        _,c,weight=name.split("|")
        cw=None if weight=="none" else "balanced"
        return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),
          StandardScaler(),LogisticRegression(C=float(c),class_weight=cw,max_iter=1500,solver="lbfgs"))
    if name.startswith("RANDOM_FOREST"):
        _,leaf,weight=name.split("|")
        cw=None if weight=="none" else "balanced_subsample"
        return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),
          RandomForestClassifier(n_estimators=300,min_samples_leaf=int(leaf),max_features=.8,
            class_weight=cw,n_jobs=2,random_state=2026))
    if name=="HIST_GRADIENT":
        return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),
          HistGradientBoostingClassifier(max_iter=180,learning_rate=.05,max_leaf_nodes=15,
            l2_regularization=5,random_state=2026))
    raise ValueError(name)

def make_odds_frame(path):
    raw=pd.read_csv(path,low_memory=False)
    needed={"date","league_code","home_team","away_team",*ODDS}
    if needed-set(raw.columns):raise SystemExit("ONE_X_TWO_ODDS_REQUIRED_FIELDS_MISSING")
    raw["date"]=pd.to_datetime(raw.date,errors="coerce").dt.strftime("%Y-%m-%d")
    raw["league"]=raw.league_code.astype(str).str.upper().str.strip()
    raw["home"]=raw.home_team.map(MOD.normalise_team);raw["away"]=raw.away_team.map(MOD.normalise_team)
    # MOD.num expects (row, key), not a scalar. Parse prices explicitly;
    # malformed or absent values become NaN and are excluded by finite checks.
    for c in ODDS:raw[c]=pd.to_numeric(raw[c],errors="coerce")
    rows=[];conflicts=0
    for k,g in raw.groupby(KEY,dropna=False,sort=False):
        vals=g[ODDS].drop_duplicates()
        if len(vals)>1:conflicts+=1;continue
        rec=dict(zip(KEY,k));rec.update(vals.iloc[0].to_dict());rows.append(rec)
    return pd.DataFrame(rows),conflicts,len(raw)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--matches",required=True);ap.add_argument("--results-dir",required=True)
    args=ap.parse_args();source=Path(args.matches);out=Path(args.results_dir)
    raw=pd.read_csv(source,low_memory=False)
    required={"date","league_code","home_team","away_team","home_goals","away_goals"}
    if required-set(raw.columns):raise SystemExit("ONE_X_TWO_SOURCE_REQUIRED_FIELDS_MISSING")
    clean=[];excluded={"invalid_date":0,"invalid_score":0,"invalid_team":0,"invalid_league":0}
    for r in raw.to_dict("records"):
        try:d=pd.Timestamp(str(r.get("date",""))[:10]).date().isoformat()
        except Exception:excluded["invalid_date"]+=1;continue
        hg,ag=MOD.num(r,"home_goals"),MOD.num(r,"away_goals")
        if hg is None or ag is None or hg<0 or ag<0 or hg>12 or ag>12 or int(hg)!=hg or int(ag)!=ag:
            excluded["invalid_score"]+=1;continue
        rh,ra=str(r.get("home_team","")),str(r.get("away_team",""))
        if MOD.invalid_team_name(rh) or MOD.invalid_team_name(ra):excluded["invalid_team"]+=1;continue
        h,a=MOD.normalise_team(rh),MOD.normalise_team(ra);lg=str(r.get("league_code","")).strip().upper()
        if not lg:excluded["invalid_league"]+=1;continue
        clean.append({"date":d,"league":lg,"home":h,"away":a,"hg":int(hg),"ag":int(ag),
          "home_shots":MOD.num(r,"home_shots"),"away_shots":MOD.num(r,"away_shots"),
          "home_sot":MOD.num(r,"home_sot"),"away_sot":MOD.num(r,"away_sot")})
    clean.sort(key=lambda x:(x["date"],x["league"],x["home"],x["away"]))
    seen={};dedup=[]
    for r in clean:
        k=tuple(r[x] for x in KEY)
        if k in seen and seen[k]!=(r["hg"],r["ag"]):raise SystemExit("ONE_X_TWO_CONFLICTING_SCORE")
        if k not in seen:seen[k]=(r["hg"],r["ag"]);dedup.append(r)
    frame=MOD.build_point_in_time_rows(dedup)
    frame["outcome_code"]=np.where(frame.result.eq("H"),0,np.where(frame.result.eq("D"),1,2))
    frame["date"]=pd.to_datetime(frame.date).dt.strftime("%Y-%m-%d")
    odds_df,odds_conflicts,raw_n=make_odds_frame(source)
    data=frame.merge(odds_df,on=KEY,how="left",validate="one_to_one")
    market=np.full((len(data),3),np.nan)
    for i,r in enumerate(data.itertuples(index=False)):
        q=implied(r)
        if q is not None:market[i]=q
    odds_ok=np.isfinite(market).all(axis=1)
    data["odds_available"]=odds_ok.astype(int)
    for c in range(3):data[f"market_p{c}"]=np.where(odds_ok,market[:,c],np.nan)

    drop={"date","home","away","home_goals","away_goals","total_goals","result","low_high","outcome_code",
          "actual_total","actual_outcome","actual_profile"}
    feature_frame=data.drop(columns=[c for c in drop if c in data])
    X=pd.get_dummies(feature_frame,columns=["league"],dummy_na=True,dtype=float)
    groups=MOD.feature_groups(X)
    date=pd.to_datetime(data.date)
    train=(date<pd.Timestamp("2026-01-01")).to_numpy()
    val=((date>=pd.Timestamp("2026-01-01"))&(date<pd.Timestamp("2026-04-01"))).to_numpy()
    prehold=(date<pd.Timestamp("2026-04-01")).to_numpy()
    hold=(date>=pd.Timestamp("2026-04-01")).to_numpy()
    y=data.outcome_code.to_numpy(int)
    if train.sum()<2500 or val.sum()<500 or hold.sum()<500:raise SystemExit("ONE_X_TWO_INSUFFICIENT_CHRONOLOGICAL_SPLITS")
    candidates=[]
    for feature_set in ["recent_form","recent_plus_venue","recent_venue_h2h"]:
        cols0=[c for c in groups[feature_set] if c in X.columns and not X.loc[train,c].isna().all()]
        for add_odds in [False,True]:
            cols=cols0+([f"market_p{i}" for i in range(3)] if add_odds else [])
            model_rows=np.where(train & (odds_ok if add_odds else np.ones(len(data),dtype=bool)))[0]
            # Evaluate all candidates on the same valid-odds cohort for fair model comparison.
            valid_rows=np.where(val & odds_ok)[0]
            hold_rows=np.where(hold & odds_ok)[0]
            if len(model_rows)<2500 or len(valid_rows)<300 or len(hold_rows)<300:continue
            specs=[f"LOGISTIC|{c}|{cw}" for c in [.1,1,10] for cw in ["none","balanced"]]
            specs += [f"RANDOM_FOREST|{leaf}|{cw}" for leaf in [20,50] for cw in ["none","balanced"]]
            specs += ["HIST_GRADIENT"]
            for spec in specs:
                model=make_model(spec)
                model.fit(X.loc[model_rows,cols],y[model_rows])
                pv=align_proba(model,X.loc[valid_rows,cols])
                m=metrics(y[valid_rows],pv)
                candidates.append({"feature_set":feature_set,"odds_features":add_odds,"model":spec,
                  "columns_n":len(cols),"validation_n":len(valid_rows),"validation":m,"columns":cols})
    if not candidates:raise SystemExit("ONE_X_TWO_NO_MODEL_CANDIDATES")
    candidates.sort(key=lambda z:(z["validation"]["logloss"],-z["validation"]["accuracy_pct"]))
    selected=candidates[0]
    odds_rows=np.where(odds_ok)[0]
    valid_odds=np.where(val & odds_ok)[0];hold_odds=np.where(hold & odds_ok)[0]
    if len(valid_odds)<300 or len(hold_odds)<300:raise SystemExit("ONE_X_TWO_MARKET_ODDS_COVERAGE_TOO_LOW")
    # Refit the winning ML specification using all data strictly prior to holdout.
    selected_spec=selected["model"];selected_cols=selected["columns"]
    use_odds=selected["odds_features"]
    fit_rows=np.where(prehold & (odds_ok if use_odds else np.ones(len(data),dtype=bool)))[0]
    eval_rows=np.where(hold & (odds_ok if use_odds else np.ones(len(data),dtype=bool)))[0]
    final=make_model(selected_spec);final.fit(X.loc[fit_rows,selected_cols],y[fit_rows])
    model_hold=align_proba(final,X.loc[eval_rows,selected_cols])
    market_hold=market[eval_rows]
    if not np.isfinite(market_hold).all():raise SystemExit("ONE_X_TWO_HOLDOUT_MARKET_PROBABILITIES_MISSING")
    blend_grid=[]
    # Compare ML-only, market-only, and weights, selected on the validation cohort.
    val_rows=valid_odds
    if use_odds:
        # Candidate's validation cohort uses odds rows, consistent with its training availability.
        vm=selected["validation"]
    else:
        vm=None
    # Retrain winning model on the exact validation training window for the fair weight search.
    tune_fit=np.where(train & (odds_ok if use_odds else np.ones(len(data),dtype=bool)))[0]
    tune=make_model(selected_spec);tune.fit(X.loc[tune_fit,selected_cols],y[tune_fit])
    tune_rows=np.where(val & odds_ok)[0]
    model_val=align_proba(tune,X.loc[tune_rows,selected_cols])
    market_val=market[tune_rows]
    for w in np.round(np.arange(0,1.001,.025),3):
        p=(1-w)*model_val+w*market_val
        blend_grid.append({"market_weight":float(w),**metrics(y[tune_rows],p)})
    best=min(blend_grid,key=lambda z:(z["logloss"],-z["accuracy_pct"]))
    w=float(best["market_weight"])
    hold_mix=(1-w)*model_hold+w*market_hold
    report={
      "experiment":"V0.5_INDEPENDENT_1X2_CLASSIFIER",
      "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
      "source_rows":raw_n,"clean_unique_matches":len(frame),"excluded":excluded,
      "odds_conflicting_exact_keys":odds_conflicts,"odds_valid_matches":int(odds_ok.sum()),
      "train_period":["source_start","2025-12-31"],"validation_period":["2026-01-01","2026-03-31"],
      "holdout_period":["2026-04-01",str(date[hold].max().date())],
      "train_n":int(train.sum()),"validation_n":int(val.sum()),"holdout_n":int(hold.sum()),
      "validation_model_leaderboard":[{"feature_set":c["feature_set"],"odds_features":c["odds_features"],
        "model":c["model"],"columns_n":c["columns_n"],"validation_n":c["validation_n"],"metrics":c["validation"]} for c in candidates],
      "selected_by_validation":{"feature_set":selected["feature_set"],"odds_features":use_odds,
        "model":selected_spec,"columns_n":len(selected_cols),"validation":selected["validation"]},
      "holdout_n_odds_valid":len(eval_rows),
      "holdout_model_only":metrics(y[eval_rows],model_hold),
      "holdout_market_only":metrics(y[eval_rows],market_hold),
      "selected_market_blend_weight":w,
      "blend_validation":best,
      "holdout_blend":metrics(y[eval_rows],hold_mix),
      "blend_validation_grid":blend_grid,
      "holdout_confidence_coverage":[
        {"min_confidence":float(t),"n":int((hold_mix.max(axis=1)>=t).sum()),
         "coverage_pct":100*float((hold_mix.max(axis=1)>=t).mean()),
         "metrics":metrics(y[eval_rows][hold_mix.max(axis=1)>=t],hold_mix[hold_mix.max(axis=1)>=t])}
        for t in np.round(np.arange(.35,.901,.025),3) if (hold_mix.max(axis=1)>=t).any()],
      "holdout_by_league":[],
      "draw_handling":"Native 3-class probabilities. No forced draw class, no post-hoc thresholding.",
      "timestamp_governance":"Odds are exploratory until independently verified pre-kickoff observation timestamps are available.",
      "research_status":"RESEARCH_ONLY_NOT_PROMOTED"
    }
    league_rows=[]
    for lg in sorted(data.iloc[eval_rows].league.unique()):
        loc=np.where(data.iloc[eval_rows].league.to_numpy()==lg)[0]
        if len(loc)<30:continue
        league_rows.append({"league":lg,**metrics(y[eval_rows][loc],hold_mix[loc])})
    report["holdout_by_league"]=league_rows
    (out/"v05_independent_1x2_classifier.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"selected":report["selected_by_validation"],"holdout_model_only":report["holdout_model_only"],
      "holdout_market_only":report["holdout_market_only"],"selected_market_blend_weight":w,
      "holdout_blend":report["holdout_blend"],"holdout_n_odds_valid":len(eval_rows)},indent=2,allow_nan=False))

if __name__=="__main__":main()
