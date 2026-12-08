"""OpenSource Scout — Streamlit UI."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")
st.caption("Find open-source projects and verified beginner issues.")

with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. artificial intelligence, python")
    with col2:
        language = st.selectbox("Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"])
    submitted = st.form_submit_button("Search", type="primary")

if submitted and topic:
    st.info(f"DEBUG 1: Searching for {topic}...")
    
    try:
        repos = find_repositories(topic, language=language or None, limit=5)
        st.success(f"DEBUG 2: Found {len(repos)} repos.")
    except Exception as e:
        st.error(f"DEBUG 2 ERROR (find_repositories): {e}")
        st.stop()

    if not repos:
        st.warning("No repositories found. Try another topic.")
    else:
        for repo in repos:
            st.subheader(f"⭐ {repo.stars:,} · {repo.full_name} · {repo.language}")
            st.write(repo.description or "_No description._")
            
            try:
                repo = attach_issues(repo)
                st.write("DEBUG 3: Issues fetched.")
            except Exception as e:
                st.error(f"DEBUG 3 ERROR (attach_issues): {e}")

            st.markdown("### 🤖 AI Summary")
            st.write("DEBUG 4: About to call summarize_repo...")
            
            try:
                result = summarize_repo(repo)
                st.success(f"DEBUG 5: AI Summary -> {result.summary}")
            except Exception as e:
                st.error(f"DEBUG 5 ERROR (summarize_repo): {e}")
            
            st.divider()

st.sidebar.write("Version: 2.0.2 DEBUG")