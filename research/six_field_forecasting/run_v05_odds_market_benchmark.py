#!/usr/bin/env python3
"""Research-only OMI odds benchmark and market/model blend.

Uses exact date + league + normalised home/away identities. No fuzzy joins.
Odds are explicitly exploratory because the recovered archive does not carry
an independently verified market-observation timestamp.
"""
from __future__ import annotations
import argparse, json, math, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import poisson


def norm_team(value: object) -> str:
    import re, unicodedata
    s = re.sub(r"^\s*\d{1,2}:\d{2}\s+", "", str(value or ""))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def to_num(x):
    try:
        v=float(x)
        return v if math.isfinite(v) else np.nan
    except Exception:
        return np.nan


def pmf_from_lambda(lam: float, max_goals: int = 40) -> np.ndarray:
    lam=max(0.05,min(12.0,float(lam)))
    p=poisson.pmf(np.arange(max_goals),lam).astype(float)
    p=np.append(p, max(0.0,1.0-float(p.sum())))
    p/=p.sum()
    return p


def implied_three_way(row):
    odds=np.array([row.b365_home,row.b365_draw,row.b365_away],dtype=float)
    if not np.isfinite(odds).all() or (odds<=1.01).any(): return None
    inv=1.0/odds
    return inv/inv.sum()


def implied_over25(row):
    odds=np.array([row.max_under25,row.max_over25],dtype=float)
    if not np.isfinite(odds).all() or (odds<=1.01).any(): return None
    inv=1.0/odds
    p=inv/inv.sum()
    return float(p[1])


def valid_pair(under,over):
    try: return math.isfinite(float(under)) and math.isfinite(float(over)) and float(under)>1.01 and float(over)>1.01
    except Exception: return False


def metrics_1x2(y,p):
    pred=p.argmax(axis=1)
    hit=pred==y
    draws=(y==1); pred_draw=(pred==1)
    onehot=np.eye(3)[y]
    return {
      'n':int(len(y)), 'accuracy_pct':100*float(hit.mean()),
      'logloss':float(-np.log(np.clip(p[np.arange(len(y)),y],1e-12,1)).mean()),
      'brier':float(((p-onehot)**2).sum(axis=1).mean()),
      'draw_recall_pct':100*float((pred_draw&draws).sum()/max(1,draws.sum())),
      'draw_precision_pct':100*float((pred_draw&draws).sum()/max(1,pred_draw.sum())),
      'draw_predicted_n':int(pred_draw.sum()),
      'home_recall_pct':100*float((hit[y==0]).mean()) if (y==0).any() else None,
      'away_recall_pct':100*float((hit[y==2]).mean()) if (y==2).any() else None,
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--matches',required=True)
    ap.add_argument('--results-dir',required=True)
    args=ap.parse_args()
    root=Path(args.results_dir)
    source=Path(args.matches)
    pred=pd.read_csv(root/'weekly_oos_predictions.csv',low_memory=False)
    pred=pred[pred.variant.eq('recent_venue_h2h')].copy()
    pred['date']=pd.to_datetime(pred.date).dt.strftime('%Y-%m-%d')
    pred['league_key']=pred.league.astype(str).str.upper().str.strip()
    pred['home_key']=pred.home_team.map(norm_team)
    pred['away_key']=pred.away_team.map(norm_team)
    keys=['date','league_key','home_key','away_key']
    if pred.duplicated(keys).any(): raise SystemExit('ODDS_JOIN_BLOCKED_DUPLICATE_OOS_FIXTURE_KEYS')

    raw=pd.read_csv(source,low_memory=False)
    required={'date','league_code','home_team','away_team','b365_home','b365_draw','b365_away','max_over25','max_under25'}
    if required-set(raw.columns): raise SystemExit('ODDS_JOIN_BLOCKED_REQUIRED_ODDS_COLUMNS_MISSING')
    raw['date']=pd.to_datetime(raw.date,errors='coerce').dt.strftime('%Y-%m-%d')
    raw['league_key']=raw.league_code.astype(str).str.upper().str.strip()
    raw['home_key']=raw.home_team.map(norm_team)
    raw['away_key']=raw.away_team.map(norm_team)
    for c in ['b365_home','b365_draw','b365_away','max_over25','max_under25']:
        raw[c]=raw[c].map(to_num)
    # Exact duplicate source identities are accepted only when their odds payloads agree.
    grouped=[]; conflicting=0
    for k,g in raw.groupby(keys,dropna=False,sort=False):
        vals=g[['b365_home','b365_draw','b365_away','max_over25','max_under25']].drop_duplicates()
        if len(vals)>1: conflicting+=1; continue
        rec=dict(zip(keys,k)); rec.update(vals.iloc[0].to_dict()); grouped.append(rec)
    odds=pd.DataFrame(grouped)
    merged=pred.merge(odds,on=keys,how='left',validate='one_to_one',indicator=True)
    matched=int((merged._merge=='both').sum())
    merged=merged.drop(columns='_merge')
    merged['date_dt']=pd.to_datetime(merged.date)
    validation=merged.date_dt<pd.Timestamp('2026-04-01')
    holdout=~validation

    # 1X2 implied odds probabilities and probability-preserving blend.
    trip=[]
    for r in merged.itertuples(index=False): trip.append(implied_three_way(r))
    odds_valid=np.array([x is not None for x in trip],dtype=bool)
    market_probs=np.full((len(merged),3),np.nan)
    for i,x in enumerate(trip):
        if x is not None: market_probs[i]=x
    base_probs=merged[['p_home','p_draw','p_away']].to_numpy(dtype=float)
    y=merged.actual_outcome.astype(int).to_numpy()
    val_idx=np.where(validation.to_numpy()&odds_valid)[0]
    hold_idx=np.where(holdout.to_numpy()&odds_valid)[0]
    if len(val_idx)<1000 or len(hold_idx)<300: raise SystemExit(f'ODDS_JOIN_BLOCKED_INSUFFICIENT_1X2_ODDS_COVERAGE val={len(val_idx)} hold={len(hold_idx)}')
    odds_grid=[]
    for w in np.round(np.arange(0,1.01,.05),2):
        pp=(1-w)*base_probs[val_idx]+w*market_probs[val_idx]
        pp=np.clip(pp,1e-12,1);pp/=pp.sum(axis=1,keepdims=True)
        odds_grid.append({'market_weight':float(w),'validation':metrics_1x2(y[val_idx],pp)})
    best1=min(odds_grid,key=lambda z:z['validation']['logloss'])
    w1=best1['market_weight']
    hold_mix=(1-w1)*base_probs[hold_idx]+w1*market_probs[hold_idx]
    hold_mix=np.clip(hold_mix,1e-12,1);hold_mix/=hold_mix.sum(axis=1,keepdims=True)
    one_x_two={
      'odds_rows_matched':matched,'odds_complete_n':int(odds_valid.sum()),
      'validation_n':len(val_idx),'holdout_n':len(hold_idx),
      'odds_only_validation':metrics_1x2(y[val_idx],market_probs[val_idx]),
      'odds_only_holdout':metrics_1x2(y[hold_idx],market_probs[hold_idx]),
      'base_only_validation':metrics_1x2(y[val_idx],base_probs[val_idx]),
      'base_only_holdout':metrics_1x2(y[hold_idx],base_probs[hold_idx]),
      'blend_weight_selected_validation':w1,
      'blend_validation':best1['validation'],
      'blend_holdout':metrics_1x2(y[hold_idx],hold_mix),
      'validation_weight_grid':odds_grid,
    }

    # Over/Under 2.5 odds -> P(3+), invert Poisson tail and blend total intensity.
    high_market=np.array([implied_over25(r) if valid_pair(r.max_under25,r.max_over25) else np.nan for r in merged.itertuples(index=False)],dtype=float)
    total_idx_val=np.where(validation.to_numpy()&np.isfinite(high_market))[0]
    total_idx_hold=np.where(holdout.to_numpy()&np.isfinite(high_market))[0]
    if len(total_idx_val)<1000 or len(total_idx_hold)<300: raise SystemExit(f'ODDS_JOIN_BLOCKED_INSUFFICIENT_OU25_COVERAGE val={len(total_idx_val)} hold={len(total_idx_hold)}')
    lambdam=[]
    for q in high_market:
        if not np.isfinite(q): lambdam.append(np.nan); continue
        q=min(.995,max(.005,float(q)))
        try: l=brentq(lambda z: 1.0-poisson.cdf(2,z)-q,0.05,12.0)
        except Exception: l=np.nan
        lambdam.append(l)
    lambdam=np.array(lambdam,dtype=float)
    base_lam=merged.expected_total.astype(float).to_numpy()
    yt=merged.actual_total.astype(int).to_numpy()
    dist_grid=[]
    for w in np.round(np.arange(0,1.01,.05),2):
        lam=(1-w)*base_lam[total_idx_val]+w*lambdam[total_idx_val]
        probs=np.vstack([pmf_from_lambda(x) for x in lam])
        obs=np.minimum(yt[total_idx_val],40)
        ll=float(-np.log(np.clip(probs[np.arange(len(obs)),obs],1e-12,1)).mean())
        pred_total=probs.argmax(axis=1)
        exact=100*float((pred_total==obs).mean())
        dist_grid.append({'market_weight':float(w),'validation_total_logloss':ll,'validation_exact_modal_accuracy_pct':exact})
    bestt=min(dist_grid,key=lambda z:z['validation_total_logloss'])
    wt=bestt['market_weight']
    def total_metrics(idx,w):
        lam=(1-w)*base_lam[idx]+w*lambdam[idx]
        probs=np.vstack([pmf_from_lambda(x) for x in lam])
        obs=np.minimum(yt[idx],40)
        high=probs[:,3:].sum(axis=1); low=1-high
        profile=(high>low).astype(int)
        actual_profile=(obs>2).astype(int)
        modal=probs.argmax(axis=1)
        selected=np.where(actual_profile==1,high,low)
        return {
          'n':len(idx),'exact_modal_total_accuracy_pct':100*float((modal==obs).mean()),
          'total_distribution_logloss':float(-np.log(np.clip(probs[np.arange(len(obs)),obs],1e-12,1)).mean()),
          'low_high_accuracy_pct':100*float((profile==actual_profile).mean()),
          'low_high_logloss':float(-np.log(np.clip(selected,1e-12,1)).mean()),
          'mean_lambda':float(lam.mean()),
        }
    total_model={
      'validation_n':len(total_idx_val),'holdout_n':len(total_idx_hold),
      'base_only_validation':total_metrics(total_idx_val,0.0),
      'base_only_holdout':total_metrics(total_idx_hold,0.0),
      'over25_market_implied_lambda_validation':total_metrics(total_idx_val,1.0),
      'over25_market_implied_lambda_holdout':total_metrics(total_idx_hold,1.0),
      'blend_weight_selected_validation':wt,
      'blend_validation':bestt,
      'blend_holdout':total_metrics(total_idx_hold,wt),
      'validation_weight_grid':dist_grid,
    }

    report={
      'experiment':'V0.5_ODDS_AUGMENTED_BENCHMARK',
      'source_file_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
      'input_rows':len(pred),'raw_source_rows':len(raw),'exact_key_groups':len(odds),
      'source_duplicate_conflict_keys_excluded':conflicting,
      'exact_key_match_rows':matched,'exact_key_match_rate_pct':100*matched/max(1,len(pred)),
      'validation_period':[str(merged.loc[validation,'date_dt'].min().date()),str(merged.loc[validation,'date_dt'].max().date())],
      'holdout_period':[str(merged.loc[holdout,'date_dt'].min().date()),str(merged.loc[holdout,'date_dt'].max().date())],
      'one_x_two':one_x_two,'total_goals_and_low_high':total_model,
      'timestamp_governance':{
        'odds_columns':['b365_home','b365_draw','b365_away','max_over25','max_under25'],
        'status':'EXPLORATORY_PREMATCH_ASSUMPTION_NOT_TIMESTAMP_CERTIFIED',
        'restriction':'Do not promote or write into CURRENT workbook until odds observation time is proven pre-kickoff and source trust policy is independently approved.',
      },
      'research_status':'RESEARCH_ONLY_NOT_PROMOTED',
    }
    (root/'v05_odds_market_benchmark.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'odds_join_rate_pct':report['exact_key_match_rate_pct'],'one_x_two':{k:v for k,v in one_x_two.items() if k not in ('validation_weight_grid',)},'total_goals_and_low_high':{k:v for k,v in total_model.items() if k not in ('validation_weight_grid',)}},indent=2,allow_nan=False))


if __name__=='__main__': main()
