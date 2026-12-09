"""Compact visual company research workspace."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from html import escape
from nexus.engines.research import FACTORS,WEIGHTS,LABELS,HISTORY_FIELDS,factors_for,prepare_history,history_stats

TEAL='#2dd4bf'; RED='#fb7185'; GOLD='#fbbf24'; GREY='#94a3b8'
COLORS={'BUY candidate':TEAL,'SELL warning':RED,'Value trap warning':GOLD,'Neutral':GREY,'Incomplete evidence':GREY}

def number(v,kind='score'):
    if pd.isna(v): return 'Unavailable'
    if kind=='ratio': return f'{v:.2%}'
    if kind=='turn': return f'{v:.2f}×'
    return f'{v:,.1f}'

def factor_value(k,v): return number(v,'turn' if k=='Asset turnover' else 'ratio')

def card(label,value,detail='',color='#e2e8f0'):
    st.markdown(f'<div class="nexus-kpi-card" style="min-height:112px"><div class="nexus-kpi-label">{escape(label)}</div><div style="font-size:1.65rem;font-weight:700;color:{color};margin-top:5px">{escape(str(value))}</div><div style="font-size:.82rem;color:#a9b7ca;margin-top:5px">{escape(detail)}</div></div>',unsafe_allow_html=True)

def go_to(label,workspace,tool,key):
    if st.button(label,key=key,use_container_width=True):
        st.session_state['next_workspace']=workspace; st.session_state['next_tool']=tool; st.rerun()

def compact_profile(r,full,b,s,q):
    cols=st.columns(3)
    with cols[0]: card('Screening classification',r.Signal,'Both engines must be available',COLORS[r.Signal])
    with cols[1]: card('BUY opportunity',number(r['BUY score'])+' / 100' if pd.notna(r['BUY score']) else 'Unavailable',f'Cutoff {b} · quality minimum {q}',TEAL)
    with cols[2]: card('SELL risk',number(r['SELL score'])+' / 100' if pd.notna(r['SELL score']) else 'Unavailable',f'Warning cutoff {s}',RED)
    st.subheader('Investment DNA')
    with st.container(border=True):
        left,right=st.columns(2)
        for col,names,color,title in [(left,list(WEIGHTS)[:3],TEAL,'Opportunity drivers'),(right,list(WEIGHTS)[3:],RED,'Risk drivers')]:
            with col:
                st.markdown('**'+title+'**')
                for name in names:
                    val=r[name]; text=number(val)
                    st.markdown(f'<div style="display:flex;justify-content:space-between;font-size:.86rem;margin-top:10px"><span>{name}</span><b>{text}</b></div><div style="height:8px;background:#263754;border-radius:5px;margin:4px 0 9px"><div style="height:8px;background:{color};border-radius:5px;width:{0 if pd.isna(val) else float(np.clip(val,0,100)):.2f}%"></div></div>',unsafe_allow_html=True)
        st.caption('Component scores range from 0–100. Higher opportunity scores are favorable; higher risk scores indicate greater concern.')
    st.subheader('Evidence versus sector peers')
    facts=[x for c in FACTORS for x in factors_for(r,full,c)]
    for col,key in zip(st.columns(3),['GPA','B/M','STA']):
        x=next(z for z in facts if z['key']==key)
        with col: card(x['label'],factor_value(key,x['value']),f'Sector median {factor_value(key,x["median"])} · {x["peers"]} peers')
    with st.container(border=True):
        good=sorted([x for x in facts if pd.notna(x['rank']) and ((x['key'] in [f[0] for c in list(WEIGHTS)[:3] for f in FACTORS[c]] and x['rank']>=50) or (x['key'] in [f[0] for c in list(WEIGHTS)[3:] for f in FACTORS[c]] and x['rank']<50))],key=lambda x:abs(x['rank']-50),reverse=True)
        risks=sorted([x for x in facts if pd.notna(x['rank']) and x not in good],key=lambda x:abs(x['rank']-50),reverse=True)
        for col,title,items,color in zip(st.columns(2),['Supporting evidence','Contradictory evidence'],[good,risks],[TEAL,RED]):
            with col:
                st.markdown(f'<b style="color:{color}">{title}</b>',unsafe_allow_html=True)
                for x in items[:2]:
                    st.markdown(f'**{x["label"]}: {factor_value(x["key"],x["value"])}**')
                    st.caption(f'Sector median {factor_value(x["key"],x["median"])} · factor rank {x["rank"]:.0f}/100')
                if not items: st.caption('No available comparisons in this group.')
        st.caption('Relative signals, not proof of investment merit or misconduct. Missing data stays unavailable.')
    st.subheader('Continue your research')
    for col,(label,ws,tool) in zip(st.columns(3),[('Signal Autopsy & Thesis Breaker','Company research','Signal Autopsy'),('Explore financial history','Company research','Financial Time Machine'),('Decode market expectations','Valuation & risk','Market Expectations Decoder')]):
        with col: go_to(label,ws,tool,'profile_'+tool)
    with st.expander('All peer comparisons and course ratios'):
        st.dataframe(pd.DataFrame([{'Measure':x['label'],'Company':factor_value(x['key'],x['value']),'Sector median':factor_value(x['key'],x['median']),'Other peers':x['peers'],'Factor rank':number(x['rank'])} for x in facts]),hide_index=True,use_container_width=True)
        st.caption('Sector median excludes the company; percentile rank includes it. Minimum ten observations for ranks. SNOA is an approximation.')
        metrics=['Altman Z','ROA','ROE','ROC','EBITDA/TEV','Normalized EBIT/TEV','P/E','P/B','P/S','Earnings yield','Gross margin','Operating margin','Net margin','FCFTA','CFO/assets','Current ratio','Debt/equity','Long-term leverage','Interest coverage','Asset growth','Earnings growth']
        multiples={'P/E','P/B','P/S','Current ratio','Debt/equity','Interest coverage'}
        st.dataframe(pd.DataFrame({'Measure':metrics,'Value':[number(r[k],'score' if k=='Altman Z' else 'turn' if k in multiples else 'ratio') for k in metrics]}),hide_index=True,use_container_width=True)
        st.caption('Altman Z uses the original manufacturing model; applicability to other companies varies.')

def autopsy(r,full,b,s,q):
    st.caption('Trace each score to its weighted financial inputs. Select an engine and component to inspect its contribution.')
    engine=st.radio('Engine',['BUY opportunity','SELL risk'],horizontal=True,key='autopsy_engine')
    is_buy=engine.startswith('BUY'); names=list(WEIGHTS)[:3] if is_buy else list(WEIGHTS)[3:]; color=TEAL if is_buy else RED; cut=b if is_buy else s; total=r['BUY score' if is_buy else 'SELL score']
    cols=st.columns(3)
    with cols[0]: card(engine,number(total),'/ 100 · higher '+('is more attractive' if is_buy else 'indicates more risk'),color)
    with cols[1]: card('Selected cutoff',f'{cut} / 100','Adjust in the sidebar')
    with cols[2]: card('Business quality' if is_buy else 'Risk engine',number(r['Business Quality']) if is_buy else ('Unavailable' if pd.isna(total) else ('Active' if total>=cut else 'Inactive')),f'Minimum {q}' if is_buy else 'Independent of BUY')
    with st.container(border=True):
        st.markdown('**How the score is built**')
        fig=go.Figure(); palette=[color,'#60a5fa','#a78bfa']
        # Horizontal rows show points earned and each component maximum, not raw rank.
        earned=[float(r[n]*WEIGHTS[n]) if pd.notna(r[n]) else None for n in names]; maxes=[WEIGHTS[n]*100 for n in names]
        fig.add_bar(y=names,x=maxes,orientation='h',marker_color='#263754',name='Maximum points',hovertemplate='%{y}: %{x:.0f} possible points<extra></extra>')
        fig.add_bar(y=names,x=earned,orientation='h',marker_color=palette,name='Earned points',text=[f'{v:.1f} / {m:.0f}' if v is not None else '' for v,m in zip(earned,maxes)],textposition='outside',cliponaxis=False,hovertemplate='%{y}: %{x:.2f} earned points<extra></extra>')
        fig.update_layout(barmode='overlay',height=220,margin=dict(l=8,r=60,t=12,b=30),yaxis=dict(autorange='reversed'),xaxis=dict(range=[0,55],title='Weighted points'),showlegend=False)
        st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
        if pd.isna(total): st.caption('Incomplete score: at least one required component is unavailable. Empty colored bars are missing, not zero.')
        else: st.caption(' + '.join(f'{v:.2f}' for v in earned)+f' = {total:.2f} / 100 (rounding may differ).')
    comp=st.selectbox('Inspect component',names,key='autopsy_component_'+engine); rows=factors_for(r,full,comp)
    with st.container(border=True):
        st.markdown(f'**{comp} — underlying inputs**')
        for col,x in zip(st.columns(len(rows)),rows):
            with col:
                card(x['label'],factor_value(x['key'],x['value']),f'Sector median {factor_value(x["key"],x["median"])}')
                st.metric('Factor rank / 100',number(x['rank']))
                st.caption(f'{x["weight"]:.0%} of component · {number(x["points"])} overall points')
        if pd.notna(r[comp]): st.caption(f'Component score {r[comp]:.2f}/100 × {WEIGHTS[comp]:.0%} engine weight = {r[comp]*WEIGHTS[comp]:.2f} points.')
        else: st.caption('Required input missing or insufficient sector observations. No partial component score.')
    with st.expander('Challenge the investment signal — Thesis Breaker'):
        from nexus.sections.thesis_panel import render_thesis_panel
        render_thesis_panel(r,b,s,q)
    with st.expander('Calculation details'):
        st.dataframe(pd.DataFrame([{'Factor':x['label'],'Rank':number(x['rank']),'Within-component weight':f'{x["weight"]:.0%}','Overall points':number(x['points']),'Other peers':x['peers']} for x in rows]),hide_index=True)
        st.caption('Ranks use the full sector before filters, include the issuer, and average ties. All required factors must be available; weights are experimental. SNOA is a proxy, not exact course SNOA.')

def money(v,currency):
    if pd.isna(v): return 'Unavailable'
    return f'{currency} {v/1000:,.2f}B' if abs(v)>=1000 else f'{currency} {v:,.2f}M'

def history(h,currency):
    h=prepare_history(h).reset_index(drop=True)
    field_label=st.selectbox('Financial measure',list(HISTORY_FIELDS),key='history_measure'); field,kind=HISTORY_FIELDS[field_label]; stats=history_stats(h,field,kind)
    if not stats['observations']: st.info('No reported observations for this measure. Choose another measure.'); return
    val=stats['latest']; ratio=kind=='ratio'; date=stats['date'].strftime('%Y-%m-%d')
    def change(v): return 'Unavailable' if pd.isna(v) else (f'{v*100:+.2f} pp' if ratio else f'{v:+.1%}')
    cols=st.columns(3)
    with cols[0]: card('Latest reported '+field_label,number(val,'ratio') if ratio else money(val,currency),date)
    with cols[1]: card('Year-over-year change',change(stats['yoy']),f'vs {stats["previous_date"].date()}' if stats['previous_date'] is not None else 'Comparable prior year required')
    with cols[2]: card('Change across history' if ratio else 'Annualized growth (CAGR)',change(stats['span']),f'{stats["first_date"].date()} → {date}' if stats['years'] else 'Two valid periods required')
    # Insert explicit missing years where the source skips fiscal years, and retain NaNs in the source.
    y=pd.to_numeric(h[field],errors='coerce'); x=h.fiscal_period_end; scale=100 if ratio else (1000 if y.abs().max()>=1000 else 1); units='%' if ratio else f'{currency} '+('billions' if scale==1000 else 'millions'); ploty=y*100 if ratio else y/scale
    dates=[]; values=[]
    for i,(d,v) in enumerate(zip(x,ploty)):
        if i and (d-x.iloc[i-1]).days>400: dates.append(x.iloc[i-1]+pd.Timedelta(days=365)); values.append(None)
        dates.append(d); values.append(None if pd.isna(v) else float(v))
    with st.container(border=True):
        st.markdown(f'**{field_label} through time**')
        fig=go.Figure(go.Scatter(x=dates,y=values,mode='lines+markers',connectgaps=False,line=dict(color=TEAL,width=3),marker=dict(size=8),hovertemplate='%{x|%Y-%m-%d}<br>%{y:,.2f}<extra></extra>'))
        fig.update_layout(height=320,margin=dict(l=5,r=20,t=15,b=30),xaxis=dict(title='Fiscal year end',tickmode='array',tickvals=list(x),ticktext=[d.strftime('%Y') for d in x]),yaxis=dict(title=units,ticksuffix='%' if ratio else ''),showlegend=False)
        st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
        st.caption(f'{stats["observations"]} of {len(h)} stored periods contain this measure. Missing years and values are not interpolated.')
    with st.expander('Reported annual values and year-over-year changes'):
        records=[]
        for i,row in h.iterrows():
            prefix=h.iloc[:i+1]; ss=history_stats(prefix,field,kind); v=row[field]; records.append({'Fiscal year end':str(row.fiscal_period_end.date()),field_label:number(v,'ratio') if ratio else money(v,currency),'Year-over-year change':change(ss['yoy']) if pd.notna(v) else 'Unavailable'})
        st.dataframe(pd.DataFrame(records),hide_index=True,use_container_width=True)
    st.caption('Historical financial statements only; not a historical trading signal or point-in-time backtest. CAGR uses elapsed calendar years and requires positive endpoints.')
