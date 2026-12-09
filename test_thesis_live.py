"""Regression tests against the actual scored snapshot; no Streamlit dependency."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from nexus.engines.breakpoints import WEIGHTS, BUY_NAMES, boundaries, scenario
from nexus.engines.live import calculate

ROOT=Path(__file__).resolve().parents[1]

def run_checks():
    d=calculate(pd.read_csv(ROOT/'universe.csv'),pd.read_csv(ROOT/'data/real/financial_statements_annual.csv')).dropna(subset=['BUY score','SELL score']).set_index('ticker')
    assert len(d)>0
    n=0
    for _,r in d.iterrows():
        for b,s,q in [(55,57,54),(80,75,65),(0,0,0),(100,100,100)]:
            for p in boundaries(r,b,s,q):
                name=p['component']; is_buy=name in BUY_NAMES; gate='buy_pass' if is_buy else 'sell_pass'
                low=scenario(r,name,0,b,s,q); high=scenario(r,name,100,b,s,q)
                assert p['reachable']==(low[gate]!=high[gate]),(name,p,low,high)
                orig=scenario(r,name,p['current'],b,s,q)
                assert np.isclose(orig['buy'],r['BUY score']) and np.isclose(orig['sell'],r['SELL score'])
                if p['reachable']:
                    x=p['boundary']; assert not scenario(r,name,x/2,b,s,q)[gate]
                    assert scenario(r,name,(x+100)/2,b,s,q)[gate]
                for v in (low,high):
                    assert np.isclose(v['sell' if is_buy else 'buy'],r['SELL score' if is_buy else 'BUY score'])
                n+=1
    # Regression for the previously reported quality-gate bug, using an eligible issuer.
    candidates=d[d['Business Quality']<54]
    assert not candidates.empty
    r=candidates.iloc[0]
    p=next(x for x in boundaries(r,55,57,54) if x['component']=='Fundamental Improvement')
    assert p['blocked'] and not p['reachable']
    res=scenario(r,'Fundamental Improvement',49.6,55,57,54)
    assert not res['buy_pass'] and np.isclose(res['sell'],r['SELL score'])
    print(f'{n:,} company/component/threshold combinations checked; quality gate regression passed.')


def test_thesis_live():
    run_checks()

if __name__=='__main__': run_checks()
