"""Evidence-first company research, using existing scores without changing the model."""
import pandas as pd
import streamlit as st

METRICS=[('GPA','Gross profitability',True),('B/M','Book-to-market',True),('EBIT/TEV','Operating earnings yield',True),('FCF yield','Free cash flow yield',True),('STA','Scaled accruals',False),('Liabilities/assets','Liabilities / assets',False),('Profit-cash gap change','Profit–cash gap change',False),('Revenue growth','Revenue growth',True),('Margin change','Gross margin change',True)]

def render_dna(r,full,b,s,q,attribution):
    a,c=st.columns(2)
    a.metric('Opportunity / 100',f"{r['BUY score']:.2f}" if pd.notna(r['BUY score']) else 'Unavailable')
    c.metric('Risk / 100',f"{r['SELL score']:.2f}" if pd.notna(r['SELL score']) else 'Unavailable')
    st.subheader(r.Signal)
    st.caption('Experimental screening classification, not a forecast or probability.')
    st.subheader('Investment DNA')
    a,c=st.columns(2)
    with a: attribution(r,'BUY')
    with c: attribution(r,'SELL')
    peers=full[(full.sector==r.sector)&(full.ticker!=r.name)]
    rows=[]; positives=[]; negatives=[]
    for key,label,higher in METRICS:
        v=r[key]; sample=peers[key].dropna(); med=sample.median() if len(sample)>=10 else float('nan')
        rows.append({'Measure':label,'Company':f'{v:.2%}' if pd.notna(v) else 'Unavailable','Sector median':f'{med:.2%}' if pd.notna(med) else 'Unavailable','Peers':len(sample)})
        if pd.notna(v) and pd.notna(med) and v!=med:
            favorable=(v>med)==higher
            sentence=f'**{label}: {v:.2%}** versus sector median {med:.2%} ({len(sample)} peers).'
            (positives if favorable else negatives).append(sentence)
    st.subheader('The investment debate')
    a,c=st.columns(2)
    with a:
        st.markdown('**Supporting evidence**')
        for item in positives: st.markdown(item)
        if not positives: st.caption('No favorable comparisons available.')
    with c:
        st.markdown('**Contradictory evidence**')
        for item in negatives: st.markdown(item)
        if not negatives: st.caption('No unfavorable comparisons available; this does not establish safety.')
    st.caption('Directional comparisons are research heuristics, not causal findings. Sector medians exclude the selected company and require at least ten available peers.')
    with st.expander('Sector comparison — '+str(r.sector),expanded=False):
        st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
    from nexus.sections.thesis_panel import render_thesis_panel
    render_thesis_panel(r,b,s,q)
    st.subheader('Continue investigating')
    cols=st.columns(3)
    for col,label,workspace,slug in zip(cols,['Market expectations','Stress testing','Financial history'],['Valuation & risk','Valuation & risk','Company research'],['market_expectations_decoder','corporate_stress_testing','financial_time_machine']):
        if col.button(label,key='dna_'+slug):
            from nexus.config import SECTIONS
            st.session_state['next_workspace']=workspace; st.session_state['next_tool']=next(x.title for x in SECTIONS if x.slug==slug); st.rerun()
