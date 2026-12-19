"""Optional offline Streamlit visualization for local JSON suites.

Start: python -m streamlit run agentfault/dashboard.py
"""
from __future__ import annotations
import json
from pathlib import Path
import streamlit as st
from agentfault.engine import evaluate_suite, load_json

st.set_page_config(page_title="AgentFault", page_icon="🧪", layout="centered")
st.title("🧪 AgentFault")
st.caption("Offline-first checks of recorded agent behavior. Passing is not a security certification.")
source = st.radio("Choose a test suite source", ["Example suite", "Upload JSON file"], horizontal=True)
try:
    if source == "Example suite":
        data = load_json(Path(__file__).resolve().parents[1] / "examples/demo.json")
    else:
        uploaded = st.file_uploader("Choose a JSON test suite", type=["json"])
        if uploaded is None:
            st.stop()
        data = json.load(uploaded)
    results = evaluate_suite(data)
    passed = sum(result.passed for result in results)
    st.metric("Scenarios passing", f"{passed}/{len(results)}")
    st.progress(passed / len(results))
    for result in results:
        with st.expander(("✅ " if result.passed else "❌ ") + result.scenario, expanded=not result.passed):
            for check in result.checks:
                st.write(("✅ " if check.passed else "❌ ") + check.name + " — " + check.reason)
except (ValueError, TypeError, KeyError) as err:
    st.error("Invalid suite: " + str(err))
