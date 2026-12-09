"""Pure research display calculations. No changes to the scoring model."""
import numpy as np
import pandas as pd

FACTORS={
    'Economic Value':[('EBIT/TEV',.4,False),('B/M',.3,False),('FCF yield',.3,False)],
    'Business Quality':[('GPA',.6,False),('Asset turnover',.4,False)],
    'Fundamental Improvement':[('Revenue growth',.5,False),('Margin change',.5,False)],
    'Earnings Illusion':[('STA',.6,False),('SNOA proxy',.4,False)],
    'Financial Pressure':[('Liabilities/assets',.5,False),('Leverage change',.5,False)],
    'Cash Disconnection':[('Profit-cash gap change',1.,False)],
}
WEIGHTS={'Economic Value':.45,'Business Quality':.35,'Fundamental Improvement':.2,'Earnings Illusion':.45,'Financial Pressure':.35,'Cash Disconnection':.2}
LABELS={'GPA':'Gross profitability','B/M':'Book-to-market','EBIT/TEV':'Operating earnings yield','FCF yield':'Free cash flow yield','STA':'Scaled total accruals','SNOA proxy':'Net operating assets (proxy)','Asset turnover':'Asset turnover','Revenue growth':'Annual revenue growth','Margin change':'Gross margin change','Liabilities/assets':'Liabilities / assets','Leverage change':'Liabilities / assets change','Profit-cash gap change':'Change in profit–cash gap'}

def factors_for(r,full,component):
    group=full[full.sector.eq(r.sector)]
    rows=[]
    for key,w,reverse in FACTORS[component]:
        sample=group[key].dropna(); value=r[key]; count=len(sample)
        ranks=(sample*(-1 if reverse else 1)).rank(pct=True)*100
        # Score includes issuer and uses average ranks for ties, as calculate() does.
        match=group.ticker.eq(r.name)
        rank=float(ranks.reindex(group.index[match]).iloc[0]) if count>=10 and match.sum()==1 else np.nan
        other=group.loc[~match,key].dropna()
        median=other.median() if len(other)>=10 else np.nan
        rows.append(dict(key=key,label=LABELS[key],value=value,median=median,peers=len(other),rank=rank,weight=w,points=rank*w*WEIGHTS[component]))
    return rows

HISTORY_FIELDS={'Revenue':('total_revenue_m','money'),'EBIT':('ebit_m','money'),'Net income':('net_income_m','money'),'Operating cash flow':('operating_cash_flow_m','money'),'Free cash flow (CFO − capex)':('fcf','money'),'Total assets':('total_assets_m','money'),'Gross margin':('gross_margin','ratio'),'Operating margin':('operating_margin','ratio'),'Net margin':('net_margin','ratio'),'Gross profitability (GPA)':('gpa','ratio'),'Scaled total accruals (STA)':('sta','ratio'),'Liabilities / assets':('leverage','ratio')}

def prepare_history(h):
    h=h.copy(); h['fiscal_period_end']=pd.to_datetime(h['fiscal_period_end'],errors='coerce'); h=h.dropna(subset=['fiscal_period_end']).sort_values('fiscal_period_end').drop_duplicates('fiscal_period_end')
    def num(k): return pd.to_numeric(h[k],errors='coerce').replace([np.inf,-np.inf],np.nan)
    rev=num('total_revenue_m'); assets=num('total_assets_m'); cfo=num('operating_cash_flow_m'); ni=num('net_income_m'); gross=num('gross_profit_m')
    h['fcf']=cfo-num('capex_m').abs()
    for k,a,b in [('gross_margin',gross,rev),('operating_margin',num('ebit_m'),rev),('net_margin',ni,rev),('gpa',gross,assets),('sta',ni-cfo,assets),('leverage',num('total_liabilities_m'),assets)]:
        h[k]=a/b.where(b>0)
    return h

def history_stats(h,field,kind):
    v=pd.to_numeric(h[field],errors='coerce').replace([np.inf,-np.inf],np.nan); valid=h.loc[v.notna(),'fiscal_period_end']; out=dict(latest=np.nan,date=None,previous_date=None,yoy=np.nan,span=np.nan,years=None,observations=len(valid),first_date=None)
    if valid.empty: return out
    i=valid.index[-1]; j=valid.index[0]; out.update(latest=float(v.loc[i]),date=valid.loc[i],first_date=valid.loc[j]);
    pos=h.index.get_loc(i)
    if pos>0:
        prior=h.iloc[pos-1]; days=(valid.loc[i]-prior.fiscal_period_end).days; pv=v.iloc[pos-1]
        if 330<=days<=400 and pd.notna(pv):
            out['previous_date']=prior.fiscal_period_end
            if kind=='ratio': out['yoy']=float(v.loc[i]-pv)
            elif pv>0 and v.loc[i]>=0: out['yoy']=float(v.loc[i]/pv-1)
    days=(valid.loc[i]-valid.loc[j]).days
    if days>0:
        years=days/365.2425; out['years']=years
        if kind=='ratio': out['span']=float(v.loc[i]-v.loc[j])
        elif v.loc[j]>0 and v.loc[i]>0: out['span']=float((v.loc[i]/v.loc[j])**(1/years)-1)
    return out
