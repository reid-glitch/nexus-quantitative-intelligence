from pathlib import Path
import numpy as np
import pandas as pd
from nexus.engines.live import calculate
from nexus.engines.research import FACTORS,WEIGHTS,HISTORY_FIELDS,factors_for,prepare_history,history_stats
ROOT=Path(__file__).resolve().parents[1]

def test_factor_attribution():
    d=calculate(pd.read_csv(ROOT/'universe.csv'),pd.read_csv(ROOT/'data/real/financial_statements_annual.csv'))
    for _,r in d.iterrows():
        r.name=r.ticker
        for component in FACTORS:
            actual=sum(x['points'] for x in factors_for(r,d,component))
            assert np.isclose(actual,r[component]*WEIGHTS[component],equal_nan=True),(r.name,component)
    print(f'{len(d)*len(FACTORS):,} component decompositions match the scoring engine')

def test_history():
    h=pd.read_csv(ROOT/'data/real/financial_statements_annual.csv')
    for ticker in ['MSFT','MU','AAPL','SNDK']:
        g=prepare_history(h[h.ticker.eq(ticker)]).reset_index(drop=True)
        for _,(field,kind) in HISTORY_FIELDS.items():
            result=history_stats(g,field,kind)
            assert result['observations']==g[field].notna().sum()
            if result['observations']: assert result['latest']==g[field].dropna().iloc[-1]
    ms=prepare_history(h[h.ticker.eq('MSFT')]).reset_index(drop=True)
    x=history_stats(ms,'total_revenue_m','money')
    assert np.isclose(x['latest'],331839)
    assert round(x['span']*100,1)==16.1
    assert np.isclose(x['yoy'],331839/281724-1)
    ms.loc[ms.index[-2],'total_revenue_m']=np.nan
    assert np.isnan(history_stats(ms,'total_revenue_m','money')['yoy'])
    print('48 historical metric checks; Microsoft and missing-period regression passed')

if __name__=='__main__':
    test_factor_attribution(); test_history()
