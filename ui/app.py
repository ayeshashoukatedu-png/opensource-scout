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
    with st.spinner("Searching GitHub…"):
        repos = find_repositories(topic, language=language or None, limit=5)

    if not repos:
        st.warning("No repositories found. Try another topic.")
    else:
        st.success(f"Found {len(repos)} repositories")
        
        for repo in repos:
            # Using subheader instead of expander to ensure visibility
            st.subheader(f"⭐ {repo.stars:,} · {repo.full_name} · {repo.language}")
            st.write(repo.description or "_No description._")
            st.markdown(f"[Open on GitHub]({repo.url})")

            repo = attach_issues(repo)

            if repo.issues:
                st.markdown(f"**Verified beginner issues ({len(repo.issues)})**")
                for issue in repo.issues:
                    st.markdown(f"- [{issue.title}]({issue.url}) · {issue.comments} comments")
            else:
                st.info("No open beginner issues found. Try browsing the repo's issue page.")
                st.markdown(f"[Browse all open issues on GitHub]({repo.url}/issues)")

            st.markdown("### 🤖 AI Summary")
            
            # Run AI summary directly (no caching, no expander)
            with st.spinner("Generating AI summary…"):
                try:
                    result = summarize_repo(repo)
                    st.write(result.summary)
                except Exception as e:
                    st.error(f"AI Error: {e}")
            
            st.divider()

st.sidebar.markdown("### About")
st.sidebar.info(
    "OpenSource Scout v2 finds active repos and shows **verified** `good first issue` links. "
    "AI summarizes and ranks — it never invents issues."
)