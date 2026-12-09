"""Evidence-first dashboard; no changes to scoring mathematics."""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from html import escape

COLORS={'BUY candidate':'#36d399','SELL warning':'#fb7185','Value trap warning':'#fbbf24','Neutral':'#94a3b8','Incomplete evidence':'#475569'}

def dashboard(d,b,s,q,table):
    st.markdown('<div class="nexus-eyebrow">◈ NEXUS / MARKET INTELLIGENCE</div>',unsafe_allow_html=True)
    st.title('Executive Briefing')
    st.caption('Find opportunities, investigate risk, and challenge the market’s expectations.')
    counts=d.Signal.value_counts(); cols=st.columns(4)
    for col,(label,val,color) in zip(cols,[('Research universe',len(d),'#e2e8f0'),('BUY candidates',counts.get('BUY candidate',0),COLORS['BUY candidate']),('SELL warnings',counts.get('SELL warning',0),COLORS['SELL warning']),('Potential value traps',counts.get('Value trap warning',0),COLORS['Value trap warning'])]):
        col.markdown(f'<div class="nexus-kpi-card"><div class="nexus-kpi-label">{label}</div><div style="font-size:2rem;font-weight:700;color:{color}">{val:,}</div></div>',unsafe_allow_html=True)
    left,right=st.columns([1,1])
    with left:
        with st.container(border=True):
            st.subheader('Signal distribution')
            labels=list(COLORS); values=[int(counts.get(x,0)) for x in labels]
            fig=go.Figure(go.Bar(x=values,y=labels,orientation='h',marker_color=list(COLORS.values()),text=values,textposition='outside',cliponaxis=False))
            fig.update_layout(height=250,margin=dict(l=0,r=35,t=5,b=5),yaxis=dict(autorange='reversed'),xaxis=dict(visible=False),showlegend=False)
            st.plotly_chart(fig,use_container_width=True)
            st.caption('Each company belongs to one category. Incomplete evidence is not a neutral signal.')
    with right:
        with st.container(border=True):
            st.subheader('Research coverage')
            complete=int((d.Signal!='Incomplete evidence').sum()); total=len(d)
            st.metric('Companies with both scores',f'{complete:,} / {total:,}')
            st.progress(complete/total if total else 0.)
            st.caption(f'{complete/total:.1%} of the filtered universe has both scores.' if total else 'No matching companies.')
            st.caption(f'BUY cutoff {b} · SELL cutoff {s} · Quality minimum {q}. Adjust in the sidebar. Sector ranks are fixed before filtering.')
    st.subheader('Companies to investigate')
    for col,(label,score,components) in zip(st.columns(3),[('BUY candidate','BUY score',['Economic Value','Business Quality','Fundamental Improvement']),('SELL warning','SELL score',['Earnings Illusion','Financial Pressure','Cash Disconnection']),('Value trap warning','SELL score',['Earnings Illusion','Financial Pressure','Cash Disconnection'])]):
        with col:
            with st.container(border=True):
                st.markdown(f'<span style="color:{COLORS[label]};font-weight:600">{label.upper()}</span>',unsafe_allow_html=True)
                top=d[d.Signal==label].nlargest(1,score)
                if top.empty: st.info('No matches at current thresholds.'); continue
                r=top.iloc[0]; st.subheader(str(r.ticker)); st.caption(str(r.company_name)); st.metric(score,f'{r[score]:.1f} / 100')
                driver=max(components,key=lambda x:r[x]); st.write(f'Strongest component: **{driver}** ({r[driver]:.1f}/100).')
                st.caption('Both engines trigger.' if label=='Value trap warning' else 'Relative screening signal, not a forecast.')
                if st.button('Investigate company',key='lead_'+label,use_container_width=True):
                    st.session_state['research_ticker']=r.ticker
                    st.session_state['next_workspace']='Company research'
                    from nexus.config import SECTIONS
                    st.session_state['next_tool']=SECTIONS[4].title
                    st.rerun()
    st.subheader('Research workflow')
    st.caption('Screen the universe → investigate a company → challenge its signal → test valuation assumptions → write your own investment case.')
    for col,(name,desc,workspace,tool) in zip(st.columns(4),[('Signal Autopsy','Trace the drivers behind each score.','Company research','Signal Autopsy'),('Expectations Decoder','Solve for market-implied growth.','Valuation & risk','Market Expectations Decoder'),('Thesis Fragility','Find valuation breaking points.','Valuation & risk','Investment Thesis Fragility'),('Stress Testing','Simulate revenue and margin shocks.','Valuation & risk','Corporate Stress Testing')]):
        with col:
            with st.container(border=True):
                st.markdown('**'+name+'**'); st.caption(desc)
                if st.button('Open tool',key='open_'+name,use_container_width=True):
                    st.session_state['next_workspace']=workspace; st.session_state['next_tool']=tool; st.rerun()
    with st.expander('Explore the full ranked universe'): table(d.sort_values('BUY score',ascending=False))
