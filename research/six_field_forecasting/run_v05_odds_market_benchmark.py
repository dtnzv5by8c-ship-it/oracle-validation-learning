#!/usr/bin/env python3
"""Research-only bookmaker 1X2 benchmark and reliability diagnostics.

Exact date/league/home/away identity join only. Uses no post-kickoff features.
Historical archive has no Over/Under 2.5 odds; that channel is explicitly
reported unavailable. Odds timestamps are not independently verified, so
results cannot be promoted into production or the CURRENT workbook.
"""
from __future__ import annotations
import argparse, hashlib, json, math, re, unicodedata
from pathlib import Path
import numpy as np
import pandas as pd


def norm_team(value: object) -> str:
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


def implied_three_way(row):
    odds=np.array([row.b365_home,row.b365_draw,row.b365_away],dtype=float)
    if not np.isfinite(odds).all() or (odds<=1.01).any(): return None
    inv=1.0/odds
    return inv/inv.sum()


def wilson_interval(hits,n):
    if n<=0:return [None,None]
    z=1.96;p=hits/n;den=1+z*z/n
    centre=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [100*(centre-half),100*(centre+half)]


def metrics_1x2(y,p):
    pred=p.argmax(axis=1); hit=pred==y
    draw=(y==1); pred_draw=(pred==1); onehot=np.eye(3)[y]
    return {
      'n':int(len(y)),
      'accuracy_pct':100*float(hit.mean()),
      'accuracy_95ci_pct':wilson_interval(int(hit.sum()),len(y)),
      'logloss':float(-np.log(np.clip(p[np.arange(len(y)),y],1e-12,1)).mean()),
      'multiclass_brier':float(((p-onehot)**2).sum(axis=1).mean()),
      'draw_recall_pct':100*float((pred_draw&draw).sum()/max(1,draw.sum())),
      'draw_precision_pct':100*float((pred_draw&draw).sum()/max(1,pred_draw.sum())),
      'draw_predicted_n':int(pred_draw.sum()),
      'draw_actual_n':int(draw.sum()),
      'home_recall_pct':100*float((pred[y==0]==0).mean()) if (y==0).any() else None,
      'away_recall_pct':100*float((pred[y==2]==2).mean()) if (y==2).any() else None,
    }


def calibration_bins(y,p):
    conf=p.max(axis=1); correct=(p.argmax(axis=1)==y).astype(float); out=[]
    for lo in np.arange(0.30,1.001,0.05):
        hi=min(1.000001,lo+0.05);m=(conf>=lo)&(conf<hi)
        if m.any():
            out.append({'confidence_lo':round(float(lo),2),'confidence_hi':round(float(hi),2),
                        'n':int(m.sum()),'coverage_pct':100*float(m.mean()),
                        'mean_confidence_pct':100*float(conf[m].mean()),
                        'accuracy_pct':100*float(correct[m].mean())})
    return out


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--matches',required=True)
    ap.add_argument('--results-dir',required=True)
    args=ap.parse_args()
    root=Path(args.results_dir);source=Path(args.matches)
    pred=pd.read_csv(root/'weekly_oos_predictions.csv',low_memory=False)
    pred=pred[pred.variant.eq('recent_venue_total_split_h2h')].copy()
    pred['date']=pd.to_datetime(pred.date,errors='coerce').dt.strftime('%Y-%m-%d')
    pred['league_key']=pred.league.astype(str).str.upper().str.strip()
    pred['home_key']=pred.home_team.map(norm_team);pred['away_key']=pred.away_team.map(norm_team)
    keys=['date','league_key','home_key','away_key']
    if pred.duplicated(keys).any():raise SystemExit('ODDS_JOIN_BLOCKED_DUPLICATE_OOS_FIXTURE_KEYS')

    raw=pd.read_csv(source,low_memory=False)
    required={'date','league_code','home_team','away_team','b365_home','b365_draw','b365_away'}
    if required-set(raw.columns):raise SystemExit('ODDS_JOIN_BLOCKED_REQUIRED_1X2_COLUMNS_MISSING')
    raw['date']=pd.to_datetime(raw.date,errors='coerce').dt.strftime('%Y-%m-%d')
    raw['league_key']=raw.league_code.astype(str).str.upper().str.strip()
    raw['home_key']=raw.home_team.map(norm_team);raw['away_key']=raw.away_team.map(norm_team)
    for c in ['b365_home','b365_draw','b365_away']:raw[c]=raw[c].map(to_num)
    grouped=[];conflicting=0
    for k,g in raw.groupby(keys,dropna=False,sort=False):
        vals=g[['b365_home','b365_draw','b365_away']].drop_duplicates()
        if len(vals)>1:conflicting+=1;continue
        rec=dict(zip(keys,k));rec.update(vals.iloc[0].to_dict());grouped.append(rec)
    odds=pd.DataFrame(grouped)
    merged=pred.merge(odds,on=keys,how='left',validate='one_to_one',indicator=True)
    matched=int((merged._merge=='both').sum())
    merged=merged.drop(columns='_merge')
    probs_list=[implied_three_way(r) for r in merged.itertuples(index=False)]
    valid=np.array([x is not None for x in probs_list],dtype=bool)
    market=np.full((len(merged),3),np.nan)
    for i,x in enumerate(probs_list):
        if x is not None:market[i]=x
    base=merged[['p_home','p_draw','p_away']].to_numpy(dtype=float)
    y=merged.actual_outcome.astype(int).to_numpy()
    date=pd.to_datetime(merged.date)
    val_mask=(date<pd.Timestamp('2026-04-01')).to_numpy()&valid
    hold_mask=(date>=pd.Timestamp('2026-04-01')).to_numpy()&valid
    vi=np.where(val_mask)[0];hi=np.where(hold_mask)[0]
    if len(vi)<1000 or len(hi)<300:raise SystemExit(f'ODDS_JOIN_BLOCKED_INSUFFICIENT_1X2_COVERAGE val={len(vi)} hold={len(hi)}')
    grid=[]
    for w in np.round(np.arange(0,1.001,.025),3):
        p=(1-w)*base[vi]+w*market[vi];p=np.clip(p,1e-12,1);p/=p.sum(axis=1,keepdims=True)
        grid.append({'market_weight':float(w),**metrics_1x2(y[vi],p)})
    best=min(grid,key=lambda z:(z['logloss'],z['market_weight']))
    w=float(best['market_weight'])
    mix=(1-w)*base[hi]+w*market[hi];mix=np.clip(mix,1e-12,1);mix/=mix.sum(axis=1,keepdims=True)

    base_hold=metrics_1x2(y[hi],base[hi]);market_hold=metrics_1x2(y[hi],market[hi]);blend_hold=metrics_1x2(y[hi],mix)
    # Reliability is evaluated as the correctness of the fixture forecast where a
    # team appears, separately for home/away roles. It is a diagnostic, not an
    # automatic exclusion rule. Small samples remain WATCH/INSUFFICIENT.
    hdf=merged.iloc[hi].copy();hdf['pred_idx']=mix.argmax(axis=1);hdf['hit']=hdf.pred_idx.to_numpy()==y[hi]
    hdf['confidence']=mix.max(axis=1)
    league_rows=[]
    for lg,g in hdf.groupby('league'):
        mm=metrics_1x2(g.actual_outcome.astype(int).to_numpy(),mix[g.index.to_numpy()-hdf.index.min()] if False else np.vstack(g[['p_home','p_draw','p_away']].to_numpy())) if False else None
        # use exact row positions from original joined table to preserve blend
        pos=np.array([merged.index.get_loc(ix) for ix in g.index],dtype=int)
        m=metrics_1x2(y[pos],mix[np.searchsorted(hi,pos)])
        league_rows.append({'league':lg,**m})
    team_rows=[]
    for (league,team),role in [(k,'HOME') for k in hdf.groupby(['league','home_team']).groups]+[(k,'AWAY') for k in hdf.groupby(['league','away_team']).groups]:
        g=hdf[(hdf.league.eq(league)) & (hdf.home_team.eq(team))] if role=='HOME' else hdf[(hdf.league.eq(league)) & (hdf.away_team.eq(team))]
        n=len(g)
        if n<1:continue
        hit=int(g.hit.sum());acc=100*hit/n;ci=wilson_interval(hit,n)
        # Reliability review threshold is deliberately conservative and never
        # auto-excludes from predictions in this experiment.
        status='INSUFFICIENT_SAMPLE' if n<20 else ('REVIEW_LOW_RELIABILITY' if ci[1]<base_hold['accuracy_pct'] else 'NO_EXCLUSION_SIGNAL')
        team_rows.append({'league':league,'team':team,'role':role,'n':n,'accuracy_pct':acc,'accuracy_95ci_pct':ci,
                          'mean_model_confidence_pct':100*float(g.confidence.mean()),
                          'mean_actual_goals_for':float((g.actual_home_goals if role=='HOME' else g.actual_away_goals).mean()),
                          'mean_actual_goals_against':float((g.actual_away_goals if role=='HOME' else g.actual_home_goals).mean()),
                          'diagnostic_status':status})
    team_df=pd.DataFrame(team_rows).sort_values(['role','n'],ascending=[True,False])
    league_df=pd.DataFrame(league_rows).sort_values('n',ascending=False)
    team_df.to_csv(root/'v05_team_home_away_reliability.csv',index=False)
    league_df.to_csv(root/'v05_odds_blend_by_league.csv',index=False)

    selective=[]
    conf=mix.max(axis=1);correct=(mix.argmax(axis=1)==y[hi])
    for th in np.round(np.arange(.35,.951,.025),3):
        mask=conf>=th
        if mask.any():
            selective.append({'min_confidence':float(th),'n':int(mask.sum()),'coverage_pct':100*float(mask.mean()),
                              'accuracy_pct':100*float(correct[mask].mean()),
                              'accuracy_95ci_pct':wilson_interval(int(correct[mask].sum()),int(mask.sum()))})
    report={
      'experiment':'V0.5_ODDS_AUGMENTED_1X2_AND_TEAM_HOME_AWAY_DIAGNOSTICS',
      'source_file_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
      'oos_prediction_rows':len(pred),'raw_source_rows':len(raw),'exact_key_groups':len(odds),
      'source_duplicate_conflict_keys_excluded':conflicting,
      'exact_key_match_rows':matched,'valid_1x2_odds_rows':int(valid.sum()),
      'exact_key_match_rate_pct':100*matched/max(1,len(pred)),
      'validation_period':[str(date[val_mask].min().date()),str(date[val_mask].max().date())],
      'holdout_period':[str(date[hold_mask].min().date()),str(date[hold_mask].max().date())],
      'validation_n':len(vi),'holdout_n':len(hi),
      'odds_only_validation':metrics_1x2(y[vi],market[vi]),
      'model_only_validation':metrics_1x2(y[vi],base[vi]),
      'blend_validation_selected':best,'blend_weight_grid_validation':grid,
      'holdout_comparison':{'model_only':base_hold,'market_odds_only':market_hold,'validation_selected_blend':blend_hold},
      'holdout_calibration_bins':calibration_bins(y[hi],mix),
      'holdout_selective_confidence':selective,
      'holdout_top_league_rows':league_df.head(30).to_dict('records'),
      'holdout_team_role_diagnostic_counts':team_df.diagnostic_status.value_counts().to_dict(),
      'holdout_team_role_rows':len(team_df),
      'missing_channels':{
        'max_over25_nonblank':int(raw.max_over25.notna().sum()) if 'max_over25' in raw else 0,
        'max_under25_nonblank':int(raw.max_under25.notna().sum()) if 'max_under25' in raw else 0,
        'low_high_odds_model':'NOT RUN: historical archive contains no Over/Under 2.5 odds values',
        'btts_yes':'NOT USED: source field is a realised binary result, not a pre-match prediction feature',
      },
      'timestamp_governance':{
        'odds_source':'Bet365 1X2 odds fields in recovered archive',
        'status':'EXPLORATORY_PREMATCH_ASSUMPTION_NOT_TIMESTAMP_CERTIFIED',
        'restriction':'No workbook/production use until the market observation timestamp and source trust policy are independently approved.',
      },
      'exclusion_policy':{
        'team_role_flag':'REVIEW_LOW_RELIABILITY only when n>=20 and upper 95% Wilson interval is below holdout model baseline accuracy',
        'auto_exclusions_applied':0,
        'interpretation':'Single-holdout diagnostics only. Any candidate exclusion needs repeated chronological-window confirmation and a minimum effective sample.',
      },
      'research_status':'RESEARCH_ONLY_NOT_PROMOTED',
    }
    (root/'v05_odds_market_benchmark.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'odds_join_rate_pct':report['exact_key_match_rate_pct'],'validation_n':len(vi),'holdout_n':len(hi),
                      'validation_selected_market_weight':w,'holdout_comparison':report['holdout_comparison'],
                      'holdout_selective_confidence':selective,'missing_channels':report['missing_channels'],
                      'team_role_diagnostic_counts':report['holdout_team_role_diagnostic_counts']},indent=2,allow_nan=False))


if __name__=='__main__':main()
