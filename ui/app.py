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
    topic = st.text_input("Topic", placeholder="e.g. artificial intelligence, python")
    submitted = st.form_submit_button("Search", type="primary")

if submitted and topic:
    with st.spinner("Searching GitHub…"):
        repos = find_repositories(topic, language=None, limit=5)

    if not repos:
        st.warning("No repositories found.")
    else:
        st.success(f"Found {len(repos)} repositories")
        
        for repo in repos:
            st.subheader(f"⭐ {repo.stars:,} · {repo.full_name}")
            st.write(repo.description or "_No description._")
            st.markdown(f"[Open on GitHub]({repo.url})")

            # --- AI SUMMARY FIRST (Guaranteed to render) ---
            st.markdown("### 🤖 AI Summary")
            try:
                result = summarize_repo(repo)
                st.write(result.summary)
            except Exception as e:
                st.error(f"AI Summary failed: {e}")

            st.markdown("---")

            # --- ISSUES SECOND ---
            try:
                repo = attach_issues(repo)
                if repo.issues:
                    st.markdown(f"**Verified beginner issues ({len(repo.issues)})**")
                    for issue in repo.issues:
                        st.markdown(f"- [{issue.title}]({issue.url})")
                else:
                    st.info("No open beginner issues found. Try browsing the repo's issue page.")
                    st.markdown(f"[Browse all open issues on GitHub]({repo.url}/issues)")
            except Exception as e:
                st.error(f"Failed to fetch issues: {e}")

            st.divider()