"""End-to-end Streamlit AppTest smoke tests across all 13 NEXUS sections (Stage 2A)."""

from __future__ import annotations

from pathlib import Path

import pytest
pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

from nexus.config import SECTIONS
from nexus.data import load_universe


def test_app_renders_all_13_sections_without_error() -> None:
    app_path = str(Path(__file__).resolve().parent.parent / "app.py")
    at = AppTest.from_file(app_path, default_timeout=20)
    at.run()
    assert not at.exception, f"Homepage raised exception: {at.exception}"

    groups = {"Market intelligence": [0,1,2,3], "Company research": [4,5,10], "Valuation & risk": [6,7,8,9], "Research desk": [11,12]}
    for workspace, indices in groups.items():
        at.sidebar.radio(key="workspace").set_value(workspace)
        at.run()
        assert not at.exception
        for idx in indices:
            spec = SECTIONS[idx]
            at.sidebar.radio(key="tool_"+workspace).set_value(spec.title)
            at.run()
            assert not at.exception, f"{spec.title} raised: {at.exception}"


def test_sidebar_filters_update_active_universe_count() -> None:
    total = len(load_universe())
    app_path = str(Path(__file__).resolve().parent.parent / "app.py")
    at = AppTest.from_file(app_path, default_timeout=20)
    at.run()
    assert not at.exception

    initial_captions = "\n".join(c.value for c in at.sidebar.caption)
    assert f"{total:,} / {total:,}" in initial_captions

    at.sidebar.multiselect(key="nexus_filter_sectors").select("Industrials")
    at.run()
    assert not at.exception

    filtered_captions = "\n".join(c.value for c in at.sidebar.caption)
    assert f"{total:,} / {total:,}" not in filtered_captions
    assert f"/ {total:,} real operating companies" in filtered_captions
