"""OpenSource Scout — DEBUG UI."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.clients.base import ApiError
from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")

# VISIBLE DEBUG - check if session state survives
if "saved_repos" not in st.session_state:
    st.session_state.saved_repos = []
if "save_attempts" not in st.session_state:
    st.session_state.save_attempts = 0

st.sidebar.write(f"### Debug Info")
st.sidebar.write(f"Save attempts: {st.session_state.save_attempts}")
st.sidebar.write(f"Saved repos count: {len(st.session_state.saved_repos)}")
st.sidebar.write(f"Session keys: {list(st.session_state.keys())}")

with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. python")
    with col2:
        language = st.selectbox(
            "Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"]
        )
    submitted = st.form_submit_button("Search", type="primary")

if submitted:
    with st.spinner("Searching GitHub…"):
        try:
            repos = find_repositories(topic, language=language or None, limit=3)
        except ApiError as e:
            st.error(f"❌ API Error: {e}")
            st.stop()

    if repos:
        st.success(f"Found {len(repos)} repositories")
        for repo in repos:
            st.subheader(f"⭐ {repo.stars:,} · {repo.full_name}")
            
            if st.button("💾 Save", key=f"save_{repo.full_name}"):
                st.session_state.save_attempts += 1
                st.session_state.saved_repos.append({
                    "full_name": repo.full_name,
                    "stars": repo.stars,
                })
                st.success(f"SAVED! Total: {len(st.session_state.saved_repos)}")
                # NO st.rerun() - we want to see if the state persists without it
            
            st.divider()

st.header("💾 Saved Repositories")
st.write(f"**Count: {len(st.session_state.saved_repos)}**")
if not st.session_state.saved_repos:
    st.info("No saved repos yet.")
else:
    for r in st.session_state.saved_repos:
        st.write(f"- {r['full_name']} ({r['stars']} stars)")