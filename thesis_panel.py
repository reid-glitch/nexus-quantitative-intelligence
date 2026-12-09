"""Readable score sensitivity. No chart is drawn when no boundary exists."""
import streamlit as st
import pandas as pd
from nexus.engines.breakpoints import boundaries, scenario, WEIGHTS, BUY_NAMES

COLORS={'BUY candidate':'#36d399','SELL warning':'#fb7185','Value trap warning':'#fbbf24','Neutral':'#94a3b8'}


def _meter(label,value,cutoff,color):
    value=max(0,min(100,value))
    st.markdown(f'''<div style="margin:.5rem 0 1rem"><div style="display:flex;justify-content:space-between;gap:8px;font-size:.9rem"><span>{label}</span><b>{value:.2f} / 100</b></div><div style="height:12px;position:relative;background:#263754;border-radius:6px;margin:8px 0"><div style="width:{value:.6f}%;height:100%;border-radius:6px;background:{color}"></div><div style="position:absolute;left:calc({cutoff:.6f}% - 1px);top:-4px;height:20px;width:2px;background:#f8fafc"></div></div><div style="font-size:.78rem;color:#a9b7ca">White marker: selected cutoff {cutoff:.2f}</div></div>''',unsafe_allow_html=True)


def _boundary_track(x,original,new,is_buy):
    # Separate original/scenario rows prevent marker overlaps. Visible labels explain both regions.
    low='#3d5268' if is_buy else '#135a53'; high='#135a53' if is_buy else '#743749'
    a='BUY inactive' if is_buy else 'SELL inactive'; b='BUY active' if is_buy else 'SELL active'
    st.markdown(f'''<div style="margin:16px 0"><div style="display:flex;justify-content:space-between;color:#cbd5e1;font-size:.83rem"><span>{a}</span><span>{b}</span></div><div style="position:relative;height:20px;margin:10px 0;background:linear-gradient(to right,{low} 0%,{low} {x:.8f}%,{high} {x:.8f}%,{high} 100%);border-radius:5px"><span style="position:absolute;left:calc({x:.8f}% - 1px);height:28px;top:-4px;width:2px;background:#fbbf24"></span></div><div style="display:flex;justify-content:space-between;color:#a9b7ca;font-size:.8rem"><span>0</span><b style="color:#fbbf24">Switch at {x:.2f}</b><span>100</span></div></div>''',unsafe_allow_html=True)
    for label,value,color in [('Original component',original,'#94a3b8'),('Your scenario',new,'#2dd4bf')]:
        st.markdown(f'**{label} · {value:.2f}**')
        st.markdown(f'<div style="height:7px;background:#263754;border-radius:5px;margin:0 0 12px"><div style="height:7px;width:{value:.6f}%;background:{color};border-radius:5px"></div></div>',unsafe_allow_html=True)


def render_thesis_panel(r,b,s,q):
    st.subheader('Challenge the investment signal')
    st.caption('Change one relative component score, not a real financial statement input. All other components and peer rankings are held fixed.')
    if not all(pd.notna(r[k]) for k in ['BUY score','SELL score',*WEIGHTS]):
        st.info('Both complete scores are required. Missing financial data is not treated as zero.'); return
    names=list(WEIGHTS)
    name=st.selectbox('Which part of the thesis would you challenge?',names,key='dna_component')
    original=float(r[name]); is_buy=name in BUY_NAMES
    points=boundaries(r,b,s,q); p=next(x for x in points if x['component']==name)
    key='dna_v9_shock_'+str(r.name)+'_'+name
    left,right=st.columns([1,1])
    with left:
        with st.container(border=True):
            st.markdown('**Change the assumptions**')
            st.caption(f'Original {name}: {original:.2f} / 100 · Weight {WEIGHTS[name]:.0%}')
            new=st.slider('Scenario component score',0.,100.,original,.1,key=key)
            st.button('Reset to original',key=key+'_reset',on_click=lambda: st.session_state.__setitem__(key,original),use_container_width=True)
            if p['blocked']:
                st.warning(f'BUY is blocked by the quality requirement ({r["Business Quality"]:.2f} vs {q:.2f}). Changing {name} alone cannot activate it. Try Business Quality instead.')
            elif p['reachable']:
                x=p['boundary']; direction='fall below' if original>=x else 'reach at least'; outcome=('deactivate' if original>=x else 'activate')+(' BUY eligibility' if is_buy else ' the SELL warning')
                st.markdown(f'**What would change the signal?** {name} must {direction} **{x:.2f}** to {outcome}.')
                st.caption(f'Distance from original: {abs(x-original):.2f} component points. The boundary is inclusive; rounded display only.')
                _boundary_track(x,original,new,is_buy)
            else:
                direction='active' if p['state']=='always_pass' else 'inactive'
                st.info(f'No switch within 0–100. The affected engine stays {direction} across the entire allowed range. The theoretical boundary is {p["boundary"]:.2f}.')
    with right:
        with st.container(border=True):
            st.markdown('**What changes in the investment case?**')
            result=scenario(r,name,new,b,s,q); before=scenario(r,name,original,b,s,q)
            verdict=result['verdict']; color=COLORS[verdict]
            st.markdown(f'<div style="background:#172235;border-left:4px solid {color};padding:14px;border-radius:7px"><div style="font-size:.8rem;color:#a9b7ca">SCENARIO CLASSIFICATION</div><div style="font-size:1.35rem;font-weight:700;color:{color}">{verdict}</div><div style="font-size:.85rem;margin-top:6px">{"Unchanged from original" if verdict==before["verdict"] else "Originally: "+before["verdict"]}</div></div>',unsafe_allow_html=True)
            _meter('BUY opportunity',result['buy'],b,'#36d399'); _meter('SELL risk',result['sell'],s,'#fb7185')
            st.caption(f'BUY change {result["buy"]-before["buy"]:+.2f} points · SELL change {result["sell"]-before["sell"]:+.2f} points')
            st.write(f'BUY score: {"meets" if result["buy"]>=b else "below"} cutoff · Business quality: {"meets" if result["quality"]>=q else "below"} minimum · SELL risk: {"meets" if result["sell_pass"] else "below"} warning cutoff.')
            st.caption('Both BUY conditions must be met. SELL is independent. Both active means a potential value trap.')
    with st.expander('All six breaking points — model audit'):
        rows=[]
        for p in points:
            rows.append({'Component':p['component'],'Original':f'{p["current"]:.2f}','Switch at':f'{p["boundary"]:.2f}' if p['reachable'] else 'Not attainable','Change required':f'{p["boundary"]-p["current"]:+.2f}' if p['reachable'] else '—','Explanation':{'blocked':'Quality gate blocks BUY','reachable':'Switch possible','always_pass':'Always active','always_fail':'Always inactive'}[p['state']]})
        st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
        st.caption('Changing one component at a time is a model sensitivity test, not a prediction of financial performance.')
