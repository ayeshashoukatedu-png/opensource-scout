"""OpenSource Scout — Streamlit UI."""
import sys
from pathlib import Path

# Add project root to sys.path so Streamlit Cloud can find the 'scout' package
sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")
st.caption("Find open-source projects and verified beginner issues.")


@st.cache_data(ttl=600, show_spinner=False, hash_funcs={str: lambda x: x + "v2"})
def cached_search(topic: str, language: str | None):
    repos = find_repositories(topic, language=language, limit=5)
    return [attach_issues(r) for r in repos]


@st.cache_data(ttl=3600, show_spinner=False)
def cached_summary(repo_full_name: str, repo_dict: dict):
    from scout.models.repository import Issue, Repository
    repo = Repository(**{k: v for k, v in repo_dict.items() if k != "issues"})
    repo.issues = [Issue(**i) for i in repo_dict.get("issues", [])]
    return summarize_repo(repo)


with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. artificial intelligence, python, rust")
    with col2:
        language = st.selectbox(
            "Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"]
        )
    submitted = st.form_submit_button("Search", type="primary")

if submitted and topic:
    with st.spinner("Searching GitHub…"):
        repos = cached_search(topic, language or None)

    if not repos:
        st.warning("No repositories found. Try another topic.")
    else:
        st.success(f"Found {len(repos)} repositories")
        for repo in repos:
            with st.expander(
                f"⭐ {repo.stars:,} · {repo.full_name} · {repo.language}", expanded=False
            ):
                st.write(repo.description or "_No description._")
                st.markdown(f"[Open on GitHub]({repo.url})")

                # --- Issues Section ---
                if repo.issues:
                    st.markdown(f"**Verified beginner issues ({len(repo.issues)})**")
                    for issue in repo.issues:
                        st.markdown(f"- [{issue.title}]({issue.url}) · {issue.comments} comments")
                else:
                    st.info("No open issues labeled 'good first issue' found by the API.")
                    st.markdown(f"[Browse all open issues on GitHub]({repo.url}/issues)")

                # --- Convert to dict for caching ---
                repo_dict = {
                    "full_name": repo.full_name,
                    "url": repo.url,
                    "description": repo.description,
                    "language": repo.language,
                    "stars": repo.stars,
                    "open_issues": repo.open_issues,
                    "pushed_at": repo.pushed_at,
                    "issues": [
                        {
                            "title": i.title,
                            "url": i.url,
                            "comments": i.comments,
                            "created_at": i.created_at,
                        }
                        for i in repo.issues
                    ],
                }

                # --- AI Summary Section (ALWAYS RUNS) ---
                st.markdown("---")
                with st.spinner("Generating AI summary…"):
                    result = cached_summary(repo.full_name, repo_dict)

                st.markdown("**AI summary**")
                st.write(result.summary)

st.sidebar.markdown("### About")
st.sidebar.info(
    "OpenSource Scout v2 finds active repos and shows **verified** `good first issue` links. "
    "AI summarizes and ranks — it never invents issues."
)