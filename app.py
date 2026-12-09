"""NEXUS — Quantitative Investment Intelligence (Stage 1 Streamlit Application).

Core deployment entrypoint compatible with GitHub and Streamlit Community Cloud.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from nexus.components import render_universe_filters
from nexus.config import APP_STAGE, APP_SUBTITLE, APP_TITLE, SECTIONS
from nexus.data import apply_filters, load_universe
from nexus.sections import render_section
from nexus.theme import inject_institutional_css

st.set_page_config(
    page_title=f"{APP_TITLE} — {APP_SUBTITLE}",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def _get_cached_universe() -> pd.DataFrame:
    return load_universe()


def main() -> None:
    inject_institutional_css()

    full_df = _get_cached_universe()

    st.sidebar.markdown(
        f"""
        <div class="nexus-sidebar-brand">
            <div class="nexus-sidebar-logo">◈ {APP_TITLE}</div>
            <div class="nexus-sidebar-sub">{APP_SUBTITLE}</div>
            <div class="nexus-sidebar-sub" style="color:#2DD4BF;margin-top:0.25rem;">{APP_STAGE}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    groups = {"Market intelligence": [0,1,2,3], "Company research": [4,5,10], "Valuation & risk": [6,7,8,9], "Research desk": [11,12]}
    if 'next_workspace' in st.session_state:
        st.session_state['workspace']=st.session_state.pop('next_workspace')
    workspace=st.sidebar.radio('Research workspace',list(groups),key='workspace')
    options={SECTIONS[i].title:SECTIONS[i].slug for i in groups[workspace]}
    if 'next_tool' in st.session_state:
        requested=st.session_state.pop('next_tool')
        if requested in options: st.session_state['tool_'+workspace]=requested
    tool=st.sidebar.radio('Research tool',list(options),key='tool_'+workspace)

    st.sidebar.markdown("<div class='nexus-divider'></div>", unsafe_allow_html=True)
    filters = render_universe_filters(full_df)
    filtered_df = apply_filters(full_df, filters)

    st.sidebar.markdown("<div class='nexus-divider'></div>", unsafe_allow_html=True)
    is_real = not bool(full_df["is_hypothetical"].any()) if not full_df.empty else False
    universe_label = "real operating companies" if is_real else "hypothetical companies"
    st.sidebar.caption(
        f"Active universe: {len(filtered_df):,} / {len(full_df):,} {universe_label} · "
        f"Missing financial values are retained."
    )

    st.sidebar.markdown("### Signal thresholds")
    st.session_state["nexus_thresholds"] = (st.sidebar.slider("BUY minimum score",0,100,80), st.sidebar.slider("SELL minimum score",0,100,75), st.sidebar.slider("Minimum business quality",0,100,65))
    st.session_state["nexus_shared_filtered"] = filtered_df
    render_current(options[tool])


def render_current(selected_slug):
    render_section(selected_slug, st.session_state["nexus_shared_filtered"], _get_cached_universe())


if __name__ == "__main__":
    main()
