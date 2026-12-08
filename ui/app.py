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

def search(topic: str, language: str | None):
    repos = find_repositories(topic, language=language, limit=5)
    return [attach_issues(r) for r in repos]

with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. artificial intelligence, python")
    with col2:
        language = st.selectbox("Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"])
    submitted = st.form_submit_button("Search", type="primary")

if submitted and topic:
    with st.spinner("Searching GitHub…"):
        repos = search(topic, language or None)

    if not repos:
        st.warning("No repositories found. Try another topic.")
    else:
        st.success(f"Found {len(repos)} repositories")
        
        for repo in repos:
            st.subheader(f"⭐ {repo.stars:,} · {repo.full_name} · {repo.language}")
            st.write(repo.description or "_No description._")
            st.markdown(f"[Open on GitHub]({repo.url})")

            if repo.issues:
                st.markdown(f"**Verified beginner issues ({len(repo.issues)})**")
                for issue in repo.issues:
                    st.markdown(f"- [{issue.title}]({issue.url}) · {issue.comments} comments")
            else:
                st.info("No open beginner issues found.")

            # --- AI Summary ---
            st.markdown("### 🤖 AI Summary")
            with st.spinner("Generating AI summary…"):
                try:
                    result = summarize_repo(repo)
                    st.success(result.summary)
                except Exception as e:
                    st.error(f"AI Error: {e}")
            
            st.divider()

st.sidebar.write("---")
st.sidebar.write("Version: 2.0.1 FINAL TEST")