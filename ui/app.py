"""OpenSource Scout — Streamlit UI."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.clients.base import ApiError
from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo
from scout.database import save_repo, get_saved_repos, delete_repo

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")
st.caption("Find open-source projects and verified beginner issues.")

with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. artificial intelligence, python")
    with col2:
        language = st.selectbox(
            "Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"]
        )
    submitted = st.form_submit_button("Search", type="primary")

if submitted:
    if not topic:
        st.warning("Please enter a topic to search.")
        st.stop()

    with st.spinner("Searching GitHub…"):
        try:
            repos = find_repositories(topic, language=language or None, limit=5)
        except ApiError as e:
            st.error(f"❌ API Error: {e}")
            st.stop()

    if not repos:
        st.warning("No repositories found. Try another topic.")
    else:
        st.success(f"Found {len(repos)} repositories")
        
        for repo in repos:
            st.subheader(f"⭐ {repo.stars:,} · {repo.full_name} · {repo.language}")
            st.write(repo.description or "_No description._")
            st.markdown(f"[Open on GitHub]({repo.url})")

            # --- SAVE BUTTON ---
            if st.button("💾 Save this repository", key=f"save_{repo.full_name}"):
                if save_repo(repo):
                    st.success(f"Saved {repo.full_name}!")
                    st.rerun() # Force reload to update the bottom section
                else:
                    st.info("Already saved!")

            repo = attach_issues(repo)

            st.markdown("### 🤖 AI Summary")
            with st.spinner("Generating AI summary…"):
                result = summarize_repo(repo)
                st.write(result.summary)

            st.write("")
            st.write("")

            if repo.issues:
                st.markdown(f"**Verified beginner issues ({len(repo.issues)})**")
                for issue in repo.issues:
                    st.markdown(f"- [{issue.title}]({issue.url}) · {issue.comments} comments")
            else:
                st.info("No open beginner issues found. Try browsing the repo's issue page.")
                st.markdown(f"[Browse all open issues on GitHub]({repo.url}/issues)")

            st.divider()

# --- SAVED SECTION (AT THE BOTTOM OF THE MAIN PAGE) ---
st.markdown("---")
st.header("💾 Saved Repositories")
saved = get_saved_repos()
if not saved:
    st.info("No saved repositories yet. Click 'Save this repository' above.")
else:
    for repo in saved:
        with st.expander(f"⭐ {repo['stars']:,} · {repo['full_name']} · {repo['language']}"):
            st.write(repo["description"] or "_No description._")
            st.markdown(f"[Open on GitHub]({repo['url']})")
            if st.button("❌ Remove", key=f"del_{repo['full_name']}"):
                delete_repo(repo["full_name"])
                st.rerun()