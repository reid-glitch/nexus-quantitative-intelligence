"""Stage 2B: transparent annual-statement ratios and experimental sector ranks."""
import numpy as np
import pandas as pd

def div(a,b):
    return (a/b.where(b>0)).replace([np.inf,-np.inf],np.nan)

def calculate(u,h):
    u=u.copy().set_index('ticker'); h=h[h.reporting_currency.eq(h.ticker.map(u.reporting_currency))].copy(); h=h.sort_values('fiscal_period_end',ascending=False)
    h=h.drop_duplicates(['ticker','fiscal_period_end']); h['n']=h.groupby('ticker').cumcount()
    def f(c,n=0):
        return pd.to_numeric(h[h.n==n].set_index('ticker')[c],errors='coerce').reindex(u.index)
    def valid(n):
        a=pd.to_datetime(h[h.n==0].set_index('ticker').fiscal_period_end).reindex(u.index)
        b=pd.to_datetime(h[h.n==n].set_index('ticker').fiscal_period_end).reindex(u.index)
        return (a-b).dt.days.between(330*n,400*n) & (h[h.n==n].set_index('ticker').reporting_currency.reindex(u.index)==u.reporting_currency)
    A=f('total_assets_m'); B=f('total_assets_m',1).where(valid(1)); R=f('total_revenue_m'); E=f('ebit_m'); N=f('net_income_m'); C=f('operating_cash_flow_m'); G=f('gross_profit_m'); D=f('total_debt_m'); cash=f('cash_and_equivalents_m'); L=f('total_liabilities_m'); CA=f('current_assets_m'); CL=f('current_liabilities_m'); eq=f('shareholders_equity_m'); M=u.market_cap_m.where(u.reporting_currency.eq(u.price_currency)); V=u.enterprise_value_m.where(u.reporting_currency.eq(u.price_currency)); cap=f('capex_m').abs(); F=C-cap
    u['GPA']=div(G,A); u['B/M']=div(eq,M); u['EBIT/TEV']=div(E,V); u['FCF yield']=div(F,M); u['STA']=div(N-C,A); u['ROA']=div(N,B); u['ROE']=div(N,eq); u['Gross margin']=div(G,R); u['Operating margin']=div(E,R); u['Asset turnover']=div(R,B); u['Current ratio']=div(CA,CL); u['Liabilities/assets']=div(L,A); u['Interest coverage']=div(E,f('interest_expense_m').abs()); u['ROC']=div(E,CA-cash-CL+f('short_term_debt_m')+f('ppe_net_m')); u['SNOA proxy']=div(A-cash-(L-D),A)
    u['Altman Z']=1.2*div(CA-CL,A)+1.4*div(f('retained_earnings_m'),A)+3.3*div(E,A)+.6*div(M,L)+1.0*div(R,A)
    u['Profit-cash gap change']=div((N-f('net_income_m',1))-(C-f('operating_cash_flow_m',1)),(A+B)/2).where(valid(1)); u['Leverage change']=(u['Liabilities/assets']-div(f('total_liabilities_m',1),B)).where(valid(1)); u['Margin change']=(u['Gross margin']-div(f('gross_profit_m',1),f('total_revenue_m',1))).where(valid(1)); u['Revenue growth']=div(R-f('total_revenue_m',1),f('total_revenue_m',1)).where(valid(1)); u['Normalized EBIT/TEV']=div((E+f('ebit_m',1).where(valid(1))+f('ebit_m',2).where(valid(2)))/3,V)
    u['EBITDA/TEV']=div(f('ebitda_m'),V)
    u['P/E']=div(M,N); u['P/B']=div(M,eq); u['P/S']=div(M,R)
    u['Earnings yield']=div(N,M); u['FCFTA']=div(F,B); u['CFO/assets']=div(C,B)
    u['Net margin']=div(N,R); u['Debt/equity']=div(D,eq); u['Long-term leverage']=div(f('long_term_debt_m'),A)
    u['Asset growth']=div(A-B,B)
    u['Earnings growth']=div(N-f('net_income_m',1),f('net_income_m',1)).where(valid(1))
    u['FCF']=F
    def rank(c,reverse=False):
        x=u[c]*(-1 if reverse else 1); g=x.groupby(u.sector); return (g.rank(pct=True)*100).where(g.transform('count')>=10)
    def blend(name,terms):
        # Fixed weights; no imputation or reweighting missing inputs.
        u[name]=sum(rank(c,rev)*w for c,w,rev in terms)
    blend('Economic Value',[('EBIT/TEV',.4,False),('B/M',.3,False),('FCF yield',.3,False)])
    blend('Business Quality',[('GPA',.6,False),('Asset turnover',.4,False)])
    blend('Fundamental Improvement',[('Revenue growth',.5,False),('Margin change',.5,False)])
    blend('Earnings Illusion',[('STA',.6,False),('SNOA proxy',.4,False)])
    blend('Financial Pressure',[('Liabilities/assets',.5,False),('Leverage change',.5,False)])
    u['Cash Disconnection']=rank('Profit-cash gap change')
    u['BUY score']=.45*u['Economic Value']+.35*u['Business Quality']+.2*u['Fundamental Improvement']
    u['SELL score']=.45*u['Earnings Illusion']+.35*u['Financial Pressure']+.2*u['Cash Disconnection']
    return u.reset_index()
