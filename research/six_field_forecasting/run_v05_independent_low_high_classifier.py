#!/usr/bin/env python3
"""Independent LOW/HIGH market classifier experiment, chronological holdout.

Uses only point-in-time team/league/venue/H2H features from historical results.
It is separate from the total-goals PMF and 1X2 outcome engine.
"""
from __future__ import annotations
import argparse, importlib.util, json, re, unicodedata, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PIPELINE_PATH=Path("research/six_field_forecasting/run_omi_six_field_walkforward.py")
SPEC=importlib.util.spec_from_file_location("oracle_walkforward",PIPELINE_PATH)
MOD=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MOD)

def load_clean(path):
    raw_rows=list(pd.read_csv(path,low_memory=False).to_dict("records"))
    required={"date","league_code","home_team","away_team","home_goals","away_goals"}
    if not raw_rows or required-set(raw_rows[0]):raise SystemExit("LOW_HIGH_DATA_GATED_REQUIRED_COLUMNS")
    clean=[];excluded={"invalid_date":0,"invalid_score":0,"invalid_team_identity":0,"invalid_league":0}
    for row in raw_rows:
        try:d=pd.Timestamp(str(row.get("date",""))[:10]).date().isoformat()
        except Exception:excluded["invalid_date"]+=1;continue
        hg,ag=MOD.num(row,"home_goals"),MOD.num(row,"away_goals")
        if hg is None or ag is None or hg<0 or ag<0 or hg>12 or ag>12 or int(hg)!=hg or int(ag)!=ag:
            excluded["invalid_score"]+=1;continue
        rh,ra=str(row.get("home_team","")),str(row.get("away_team",""))
        if MOD.invalid_team_name(rh) or MOD.invalid_team_name(ra):
            excluded["invalid_team_identity"]+=1;continue
        h,a=MOD.normalise_team(rh),MOD.normalise_team(ra)
        lg=str(row.get("league_code","")).strip().upper()
        if not lg:excluded["invalid_league"]+=1;continue
        if not h or not a or h==a:excluded["invalid_team_identity"]+=1;continue
        clean.append({"date":d,"league":lg,"home":h,"away":a,"hg":int(hg),"ag":int(ag),
          "home_shots":MOD.num(row,"home_shots"),"away_shots":MOD.num(row,"away_shots"),
          "home_sot":MOD.num(row,"home_sot"),"away_sot":MOD.num(row,"away_sot")})
    clean.sort(key=lambda r:(r["date"],r["league"],r["home"],r["away"]))
    exact={}
    for r in clean:
        k=(r["date"],r["league"],r["home"],r["away"])
        if k in exact and exact[k]!=(r["hg"],r["ag"]):raise SystemExit("LOW_HIGH_CONFLICTING_SCORE")
        exact[k]=(r["hg"],r["ag"])
    seen=set();dedup=[]
    for r in clean:
        k=(r["date"],r["league"],r["home"],r["away"])
        if k not in seen:seen.add(k);dedup.append(r)
    return dedup,excluded

def metric(y,p):
    y=np.asarray(y,dtype=int);p=np.clip(np.asarray(p,dtype=float),1e-12,1-1e-12)
    p=np.column_stack([1-p,p]);pred=(p[:,1]>p[:,0]).astype(int)
    hit=pred==y;onehot=np.eye(2)[y]
    bins=[]
    conf=p.max(axis=1);correct=hit.astype(float)
    ece=0.0
    for lo in np.arange(0,1,.1):
        hi=lo+.1;m=(conf>=lo)&(conf<hi if hi<1 else conf<=hi)
        if m.any():ece+=float(m.mean())*abs(float(correct[m].mean())-float(conf[m].mean()))
    return {"n":int(len(y)),"accuracy_pct":100*float(hit.mean()),
      "accuracy_95ci_pct":MOD.wilson(float(hit.mean()),len(y)),
      "logloss":float(-np.log(p[np.arange(len(y)),y]).mean()),
      "brier":float(((p-onehot)**2).sum(axis=1).mean()),
      "ece":float(ece),"low_recall_pct":100*float((pred[y==0]==0).mean()) if (y==0).any() else None,
      "high_recall_pct":100*float((pred[y==1]==1).mean()) if (y==1).any() else None}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--matches",required=True);ap.add_argument("--results-dir",required=True)
    args=ap.parse_args();out=Path(args.results_dir)
    clean,exclusions=load_clean(args.matches)
    frame=MOD.build_point_in_time_rows(clean)
    if len(frame)<3000:raise SystemExit("LOW_HIGH_TOO_FEW_CLEAN_ROWS")
    drop={"date","home","away","home_goals","away_goals","total_goals","result","low_high"}
    X=pd.get_dummies(frame.drop(columns=[c for c in drop if c in frame]),columns=["league"],dummy_na=True,dtype=float)
    groups=MOD.feature_groups(X)
    # No same-date leakage in feature builder; all team/league histories are prior-date only.
    date=pd.to_datetime(frame.date)
    train=(date<pd.Timestamp("2026-01-01")).to_numpy()
    val=((date>=pd.Timestamp("2026-01-01"))&(date<pd.Timestamp("2026-04-01"))).to_numpy()
    prehold=(date<pd.Timestamp("2026-04-01")).to_numpy()
    hold=(date>=pd.Timestamp("2026-04-01")).to_numpy()
    y=(frame.low_high=="HIGH").astype(int).to_numpy()
    if train.sum()<2500 or val.sum()<500 or hold.sum()<500:raise SystemExit("LOW_HIGH_INSUFFICIENT_CHRONOLOGICAL_SPLITS")
    candidates=[]
    feature_sets=["recent_form","recent_plus_venue","recent_venue_h2h"]
    for group_name in feature_sets:
        cols=[c for c in groups[group_name] if c in X.columns and not X.loc[train,c].isna().all()]
        if not cols:continue
        models=[]
        for C in [0.1,1.0,10.0]:
            models.append((f"LOGISTIC_C{C}",lambda C=C:make_pipeline(
                SimpleImputer(strategy="median",keep_empty_features=True),StandardScaler(),
                LogisticRegression(C=C,max_iter=1000,solver="lbfgs"))))
        models.append(("HIST_GRADIENT_BOOST",lambda:make_pipeline(
            SimpleImputer(strategy="median",keep_empty_features=True),
            HistGradientBoostingClassifier(max_iter=150,learning_rate=.05,max_leaf_nodes=15,l2_regularization=5,random_state=2026))))
        models.append(("RANDOM_FOREST",lambda:make_pipeline(
            SimpleImputer(strategy="median",keep_empty_features=True),
            RandomForestClassifier(n_estimators=250,min_samples_leaf=25,max_features=.8,n_jobs=2,random_state=2026))))
        for model_name,factory in models:
            model=factory()
            model.fit(X.loc[train,cols],y[train])
            pv=model.predict_proba(X.loc[val,cols])[:,1]
            m=metric(y[val],pv)
            candidates.append({"feature_set":group_name,"model":model_name,"columns_n":len(cols),
              "validation":m,"columns":cols})
    if not candidates:raise SystemExit("LOW_HIGH_NO_CANDIDATES")
    candidates.sort(key=lambda c:(c["validation"]["logloss"],-c["validation"]["accuracy_pct"]))
    selected=candidates[0]
    cols=selected["columns"]
    final=selected["model"]
    def build(name):
        if name.startswith("LOGISTIC_C"):
            C=float(name.rsplit("_C",1)[1])
            return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),StandardScaler(),LogisticRegression(C=C,max_iter=1000,solver="lbfgs"))
        if name=="HIST_GRADIENT_BOOST":
            return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),HistGradientBoostingClassifier(max_iter=150,learning_rate=.05,max_leaf_nodes=15,l2_regularization=5,random_state=2026))
        return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),RandomForestClassifier(n_estimators=250,min_samples_leaf=25,max_features=.8,n_jobs=2,random_state=2026))
    final=build(selected["model"])
    final.fit(X.loc[prehold,cols],y[prehold])
    ph=final.predict_proba(X.loc[hold,cols])[:,1]
    # Baseline predictions: exact fixture-key join to selected split-preserving PMF.
    pred=pd.read_csv(out/"weekly_oos_predictions.csv",low_memory=False)
    pred=pred[pred.variant.eq("recent_venue_total_split_h2h")].copy()
    pred["date"]=pd.to_datetime(pred.date)
    frame2=frame.copy();frame2["date"]=pd.to_datetime(frame2.date)
    left=frame2.loc[hold,["date","league","home","away","low_high"]].copy()
    left["actual_high"]=(left.low_high=="HIGH").astype(int)
    right=pred.loc[pred.date>=pd.Timestamp("2026-04-01"),["date","league","home_team","away_team","p_low","p_high","actual_profile"]].copy()
    right=right.rename(columns={"home_team":"home","away_team":"away"})
    joined=left.merge(right,on=["date","league","home","away"],how="inner",validate="one_to_one")
    if len(joined)<500:raise SystemExit("LOW_HIGH_BASELINE_EXACT_JOIN_FAILED")
    # Position lookup from holdout feature rows to classifier probabilities.
    hold_index=np.where(hold)[0]
    prob_map={i:ph[j] for j,i in enumerate(hold_index)}
    joined_indices=joined.index.to_numpy()
    # Rebuild exact merge with original index for deterministic alignment.
    hold_frame=frame2.loc[hold,["date","league","home","away","low_high"]].copy()
    hold_frame["row_index"]=hold_index;hold_frame["actual_high"]=(hold_frame.low_high=="HIGH").astype(int)
    aligned=hold_frame.merge(right,on=["date","league","home","away"],how="inner",validate="one_to_one")
    clf_p=np.array([prob_map[i] for i in aligned.row_index.to_numpy(dtype=int)])
    yy=aligned.actual_high.to_numpy(dtype=int)
    base_p=aligned.p_high.to_numpy(dtype=float)
    # Selective coverage curves evaluated only on the frozen holdout.
    selective=[]
    for name,pv in [("INDEPENDENT_CLASSIFIER",clf_p),("TOTAL_PMF_BASELINE",base_p)]:
        conf=np.maximum(pv,1-pv);pr=(pv>.5).astype(int);truth=yy
        for th in np.round(np.arange(.5,.951,.025),3):
            m=conf>=th
            if m.any():
                mm=metric(truth[m],pv[m])
                selective.append({"model":name,"min_confidence":float(th),"coverage_pct":100*float(m.mean()),"metrics":mm})
    # Per-league holdout comparison, minimum N=30.
    league_rows=[]
    for lg,g in aligned.groupby("league"):
        if len(g)<30:continue
        idx=g.index.to_numpy();positions=aligned.index.get_indexer(idx)
        league_rows.append({"league":lg,"n":len(g),
          "classifier":metric(g.actual_high.to_numpy(int),clf_p[positions]),
          "total_pmf":metric(g.actual_high.to_numpy(int),g.p_high.to_numpy(float))})
    pd.DataFrame(league_rows).to_csv(out/"v05_independent_low_high_by_league.csv",index=False)
    summary={
      "experiment":"V0.5_INDEPENDENT_LOW_HIGH_CLASSIFIER",
      "source_sha256":hashlib.sha256(Path(args.matches).read_bytes()).hexdigest(),
      "source_rows":len(clean),"excluded_rows":exclusions,
      "feature_builder":"Same-date batch cut-off; all histories updated after same-date fixture features are built.",
      "validation_period":["2026-01-01","2026-03-31"],"holdout_period":["2026-04-01",str(frame.loc[hold,"date"].max())],
      "train_n":int(train.sum()),"validation_n":int(val.sum()),"holdout_n":int(hold.sum()),
      "validation_candidate_leaderboard":[{"feature_set":c["feature_set"],"model":c["model"],"columns_n":c["columns_n"],"metrics":c["validation"]} for c in candidates],
      "selected_by_validation":{"feature_set":selected["feature_set"],"model":selected["model"],"columns_n":selected["columns_n"],"metrics":selected["validation"]},
      "holdout_classifier":metric(yy,clf_p),
      "holdout_total_pmf_baseline":metric(yy,base_p),
      "holdout_join_n":len(aligned),
      "holdout_selective_confidence":selective,
      "holdout_league_rows":league_rows,
      "research_status":"RESEARCH_ONLY_NOT_PROMOTED",
      "governance":["No post-kickoff features are used as predictors; shots/SOT are lagged in team history.",
        "Model family/feature group selected using Jan-Mar validation only.",
        "April-Sep holdout is not used for selection.",
        "No team or league exclusions are automatically applied."]
    }
    (out/"v05_independent_low_high_classifier.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"selected":summary["selected_by_validation"],"holdout_classifier":summary["holdout_classifier"],
      "holdout_total_pmf_baseline":summary["holdout_total_pmf_baseline"],"holdout_join_n":len(aligned)},indent=2,allow_nan=False))

if __name__=="__main__":main()
