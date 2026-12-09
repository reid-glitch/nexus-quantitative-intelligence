import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from nexus.engines.live import calculate
from nexus.engines.scenarios import equity_value, implied_growth
from nexus.data.loader import load_annual_statements

@st.cache_data
def scored(full):
    return calculate(full,load_annual_statements())

WEIGHTS={'BUY':{'Economic Value':.45,'Business Quality':.35,'Fundamental Improvement':.2},'SELL':{'Earnings Illusion':.45,'Financial Pressure':.35,'Cash Disconnection':.2}}
DESCRIPTIONS={'Economic Value':'Earnings and cash flow relative to market valuation, plus book-to-market.','Business Quality':'Gross profitability and asset turnover relative to sector peers.','Fundamental Improvement':'Annual revenue growth and change in gross margin.','Earnings Illusion':'Accruals and approximate net operating assets relative to peers.','Financial Pressure':'Liabilities relative to assets and annual change in leverage.','Cash Disconnection':'Change in earnings less change in operating cash flow, scaled by average assets.'}
COLS=['ticker','company_name','Signal','BUY score','SELL score','GPA','B/M','STA','SNOA proxy','Altman Z']
def fmt(x,percent=False):
    return ('Unavailable' if pd.isna(x) else (f'{x:.2%}' if percent else f'{x:,.2f}'))
def table(d):
    st.dataframe(d[COLS].round(3),hide_index=True,use_container_width=True)
def explain(r,b,s,q):
    return f"{r.company_name}: {r.Signal}. Opportunity score {fmt(r['BUY score'])}/100 (cutoff {b}); risk score {fmt(r['SELL score'])}/100 (cutoff {s}); business quality {fmt(r['Business Quality'])}/100 (minimum {q}). These are relative screening signals, not probabilities."
def attribution(r,label):
    weights=WEIGHTS[label]; color='#2DD4BF' if label=='BUY' else '#FB7185'
    st.subheader(label+' score attribution')
    for name,w in weights.items():
        v=r[name]*w
        st.markdown(f'**{name} — {fmt(v)} / {w*100:.0f} points**')
        if pd.notna(v):
            st.markdown(f'<div style="background:#263754;border-radius:5px;height:9px"><div style="background:{color};width:{np.clip(v/(w*100),0,1)*100:.1f}%;height:9px;border-radius:5px"></div></div>',unsafe_allow_html=True)
        st.caption(DESCRIPTIONS[name])
    st.caption('Bars show earned points as a fraction of each component maximum. Components sum to the displayed score only when all are available.')
def render_live(slug,filtered,full):
    d=scored(full); d=d[d.ticker.isin(filtered.ticker)].copy()
    b,s,q=st.session_state.get('nexus_thresholds',(80,75,65))
    buy=(d['BUY score']>=b)&(d['Business Quality']>=q); sell=d['SELL score']>=s
    d['Signal']='Neutral'; d.loc[buy,'Signal']='BUY candidate'; d.loc[sell,'Signal']='SELL warning'; d.loc[buy&sell,'Signal']='Value trap warning'; d.loc[d[['BUY score','SELL score']].isna().any(axis=1),'Signal']='Incomplete evidence'
    st.caption('Annual financial snapshot • Experimental sector-relative scores • Not validated investment recommendations')
    if slug=='market_intelligence_briefing':
        from nexus.sections.dashboard import dashboard
        dashboard(d,b,s,q,table)
        return
    if slug in ['buy_economic_value_discovery','sell_financial_forensics','value_trap_detection']:
        title,signal,score={'buy_economic_value_discovery':('Economic Value Discovery','BUY candidate','BUY score'),'sell_financial_forensics':('Financial Forensics','SELL warning','SELL score'),'value_trap_detection':('Value Trap Detection','Value trap warning','SELL score')}[slug]; st.title(title); st.write('Candidates meeting current thresholds with both engines available.'); top=d.loc[d.Signal==signal].sort_values(score,ascending=False); table(top); st.caption(f'{d[score].notna().sum()} of {len(d)} companies have a computable {score}.');
        for _,r in top.head(3).iterrows(): st.write(explain(r,b,s,q))
        return
    if slug=='mathematical_methodology':
        st.title('Mathematical Methodology'); st.markdown('**BUY:** 45% Economic Value + 35% Business Quality + 20% Fundamental Improvement. **SELL:** 45% Earnings Illusion + 35% Financial Pressure + 20% Cash Disconnection. Fixed experimental weights, not backtested. Sector percentile ranks require ten observations. Missing inputs invalidate a composite. SNOA proxy = (assets − cash − liabilities + debt)/assets; unavailable separate financial asset and liability adjustments are not included. Altman original manufacturing model is diagnostic only. Enterprise value is provider-reported; currency mismatches suppress market-based ratios.'); st.markdown('**Component definitions**');
        for name,desc in DESCRIPTIONS.items(): st.markdown(f'**{name}:** {desc}')
        st.markdown('**Within-component weights:** Economic Value: EBIT/TEV 40%, B/M 30%, FCF yield 30%; Business Quality: GPA 60%, asset turnover 40%; Fundamental Improvement: revenue growth and gross margin change 50% each; Earnings Illusion: STA 60%, SNOA proxy 40%; Financial Pressure: liabilities/assets and leverage change 50% each; Cash Disconnection: profit–cash gap change 100%. Higher sector percentiles increase the corresponding score.')
        st.subheader('Data quality review'); st.write('The original 1,086-company snapshot was screened for financial-services issuers, identified REITs, and material balance-sheet reconciliation gaps. 72 unique companies were excluded; 46 older balance-sheet observations were withheld. A reconciliation gap can reflect omitted noncontrolling interests or other classifications, not necessarily a reporting error. Original affected records and exclusion reasons are retained in data/audit. No missing figures were imputed.'); st.subheader('Score coverage audit'); audit=scored(full); st.dataframe(pd.DataFrame({'Component':list(WEIGHTS['BUY'])+list(WEIGHTS['SELL']), 'Available':[int(audit[k].notna().sum()) for k in list(WEIGHTS['BUY'])+list(WEIGHTS['SELL'])], 'Missing':[int(audit[k].isna().sum()) for k in list(WEIGHTS['BUY'])+list(WEIGHTS['SELL'])]}),hide_index=True); st.caption('Full universe before filters. Missing components are not replaced or reweighted. PMAN is not implemented; SNOA is a proxy.'); st.markdown('Scenario valuation discounts a proxy for equity cash flow (CFO less capital expenditure), assuming no net borrowing adjustments. Terminal value uses perpetual growth. It is not a full FCFE or FCFF model. Reverse valuation solves for constant five-year growth by bisection. Stress testing assumes fixed interest expense and a user-selected EBIT margin change.'); return
    if d.empty: st.info('No companies match the filters.'); return
    titles={'company_intelligence_reports':'Company Intelligence Report','signal_autopsy':'Signal Autopsy','market_expectations_decoder':'Market Expectations Decoder','valuation_laboratory':'Valuation Laboratory','corporate_stress_testing':'Corporate Stress Testing','investment_thesis_fragility':'Investment Thesis Fragility','financial_time_machine':'Financial Time Machine','investment_conclusions':'Investment Conclusions'}
    st.title(titles[slug]); t=st.selectbox('Company',d.ticker.tolist(),index=d.ticker.tolist().index(st.session_state.get('research_ticker')) if st.session_state.get('research_ticker') in d.ticker.tolist() else 0,format_func=lambda x:f'{x} — {d.set_index("ticker").loc[x,"company_name"]}'); st.session_state['research_ticker']=t; r=d.set_index('ticker').loc[t]; st.subheader(str(r.company_name)); st.caption(f"Financial reporting: {r.latest_reporting_date} • Market snapshot: {r.price_as_of_date} • {r.data_source}")
    if slug=='company_intelligence_reports':
        from nexus.sections.research import compact_profile
        compact_profile(r,scored(full),b,s,q)
        return
    if slug=='signal_autopsy':
        from nexus.sections.research import autopsy
        autopsy(r,scored(full),b,s,q)
        return
    if slug in ['company_intelligence_reports','signal_autopsy','investment_conclusions']:
        a,c=st.columns(2); a.metric('BUY opportunity / 100',fmt(r['BUY score'])); c.metric('SELL risk / 100',fmt(r['SELL score'])); st.write(explain(r,b,s,q));
        if slug=='investment_conclusions':
            st.write('Use the evidence below to write your own investment case, including a counterargument and a condition that would invalidate it.'); thesis=st.text_area('Your investment thesis',key='thesis_'+t); st.download_button('Download your research notes',f'{t} — {r.company_name}\n{thesis}',file_name=f'{t}-research.txt'); return
        a,c=st.columns(2)
        with a: attribution(r,'BUY')
        with c: attribution(r,'SELL')
        st.subheader('Financial evidence');
        for k,desc in [('GPA','Gross profit per dollar of assets.'),('B/M','Book equity relative to market value.'),('STA','Positive values indicate earnings exceed operating cash flow.'),('SNOA proxy','Approximate net operating assets relative to assets; not the exact course formula.'),('Altman Z','Original manufacturing distress model; applicability varies.')]:
            st.markdown(f'**{k}: {fmt(r[k],k!="Altman Z")}** — {desc}')
        with st.expander('Additional financial ratios'):
            metrics=['EBIT/TEV','EBITDA/TEV','Normalized EBIT/TEV','P/E','P/B','P/S','Earnings yield','FCF yield','ROA','ROE','ROC','Gross margin','Operating margin','Net margin','FCFTA','CFO/assets','Current ratio','Debt/equity','Long-term leverage','Interest coverage','Asset growth','Revenue growth','Earnings growth']
            st.dataframe(pd.DataFrame({'Measure':metrics,'Value':[fmt(r[k],k not in ['P/E','P/B','P/S','Current ratio','Debt/equity','Interest coverage']) for k in metrics]}),hide_index=True)
        return
    h=load_annual_statements(); h=h[(h.ticker==t)&(h.reporting_currency==r.reporting_currency)].sort_values('fiscal_period_end').drop_duplicates('fiscal_period_end')
    if h.empty: st.warning('No comparable annual statements.'); return
    last=h.iloc[-1]; currency=r.reporting_currency
    if slug=='financial_time_machine':
        from nexus.sections.research import history
        history(h,currency)
        return
    if slug=='corporate_stress_testing':
        rev=last.total_revenue_m; ebit=last.ebit_m; interest=abs(last.interest_expense_m)
        if not np.isfinite([rev,ebit]).all() or rev<=0: st.warning('Revenue or EBIT unavailable.'); return
        shock=st.slider('Revenue change (%)',-60,30,-15)/100; margin=st.slider('EBIT margin change (percentage points)',-30,15,-5)/100; newrev=rev*(1+shock); newebit=newrev*(ebit/rev+margin); a,c=st.columns(2); a.metric(f'Scenario revenue ({currency} m)',fmt(newrev),fmt(newrev-rev)); c.metric(f'Scenario EBIT ({currency} m)',fmt(newebit),fmt(newebit-ebit)); st.metric('Scenario interest coverage',fmt(newebit/interest if interest>0 else np.nan)); st.write('A negative EBIT indicates an operating loss in this scenario. Interest expense is held fixed; no refinancing or balance-sheet changes are assumed.'); return
    fcf=last.operating_cash_flow_m-abs(last.capex_m); target=r.market_cap_m
    if currency!=r.price_currency or not np.isfinite([fcf,target]).all() or min(fcf,target)<=0: st.warning('Scenario unavailable: positive cash flow and market capitalization in matching currencies are required.'); return
    rate=st.slider('Equity discount rate (%)',5.,25.,10.,.5)/100; terminal=st.slider('Terminal growth (%)',-2.,4.,2.,.5)/100; growth=st.slider('Annual cash flow growth (%)',-30.,50.,8.,1.)/100; value=equity_value(fcf,growth,rate,terminal); implied=implied_growth(fcf,target,rate,terminal)
    st.caption(f'Base annual CFO less capex: {fmt(fcf)} {currency} million. Five-year constant growth, then perpetual growth. Scenario assumptions, not forecasts.')
    if slug=='market_expectations_decoder':
        st.metric('Market-implied annual cash flow growth',fmt(implied,True)); st.write('This is the constant growth rate needed to match the observed equity market capitalization under your discount and terminal assumptions. It is not a consensus forecast. Unavailable means no solution within −95% to +200%.')
    elif slug=='investment_thesis_fragility':
        st.metric('Break-even base cash flow change',fmt(target/value-1,True)); st.metric('Growth cushion above break-even',f'{(growth-implied)*100:+.2f} pp' if np.isfinite(implied) else 'Unavailable'); st.write('A negative break-even cash flow change indicates the modeled valuation can absorb that proportional decline in base cash flow. A positive change indicates additional cash flow is required. Growth cushion is a percentage-point difference.')
    else:
        a,c=st.columns(2); a.metric(f'Scenario equity value ({currency} m)',fmt(value)); c.metric('Difference from market cap',fmt(value/target-1,True))
    if slug=='investment_thesis_fragility':
        st.subheader('Resilience under cash flow and discount-rate shocks')
        shocks=np.array([-.30,-.15,0,.15,.30]); rates=np.array([-.02,-.01,0,.01,.02])+rate
        z=[[100*(equity_value(fcf*(1+x),growth,y,terminal)/target-1) for x in shocks] for y in rates]
        fig=go.Figure(go.Heatmap(x=[f'{x:+.0%}' for x in shocks],y=[f'{y:.1%}' for y in rates],z=z,colorscale='RdYlGn',zmid=0,colorbar=dict(title='Gap (%)'),text=[[f'{v:+.0f}%' if np.isfinite(v) else 'N/A' for v in row] for row in z],texttemplate='%{text}'))
        fig.update_layout(xaxis_title='Base cash flow shock',yaxis_title='Discount rate',height=360)
        st.plotly_chart(fig,use_container_width=True)
        st.caption('Each cell is modeled equity value relative to observed market cap. Negative values indicate a valuation shortfall, not a predicted stock loss.')
        return
    if slug=='market_expectations_decoder':
        st.metric('Growth gap versus your scenario',f'{(implied-growth)*100:+.2f} pp' if np.isfinite(implied) else 'Unavailable')
        if np.isfinite(implied): st.write(f'The market requires {abs(implied-growth)*100:.2f} percentage points {"more" if implied>=growth else "less"} annual growth than your scenario, holding the discount rate and terminal growth fixed.')
        if len(h)>=2:
            prev=h.iloc[-2]; prior=prev.operating_cash_flow_m-abs(prev.capex_m)
            if prior>0 and 330 <= (pd.Timestamp(last.fiscal_period_end)-pd.Timestamp(prev.fiscal_period_end)).days <=400:
                st.metric('Latest annual cash flow proxy growth',fmt(fcf/prior-1,True))
    xs=np.linspace(min(-.3,implied-.05) if np.isfinite(implied) else -.3,max(.5,implied+.05) if np.isfinite(implied) else .5,100)
    fig=go.Figure(); fig.add_scatter(x=xs*100,y=[equity_value(fcf,x,rate,terminal)/1000 for x in xs],name='Scenario equity value',line=dict(color='#2DD4BF',width=3)); fig.add_hline(y=target/1000,line_dash='dash',line_color='#F59E0B',annotation_text='Observed market cap',annotation_font_color='#F59E0B')
    if np.isfinite(implied): fig.add_scatter(x=[implied*100],y=[target/1000],mode='markers',name='Break-even growth',marker=dict(color='#F59E0B',size=12))
    fig.update_layout(xaxis_title='Annual cash flow growth (%)',yaxis_title=f'Equity value ({currency} billions)',height=380,legend=dict(orientation='h')); st.plotly_chart(fig,use_container_width=True)
