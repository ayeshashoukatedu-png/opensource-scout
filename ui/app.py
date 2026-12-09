"""OpenSource Scout — Final Version with Error Handling and State."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.clients.base import ApiError
from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo
from scout.auth import get_current_user_id
from scout.db import save_repo, get_saved_repos, delete_repo

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")
st.caption("Find open-source projects and verified beginner issues.")

# --- 1. INITIALIZE SESSION STATE (C2 FIX) ---
if "repos" not in st.session_state:
    st.session_state["repos"] = []
if "current_topic" not in st.session_state:
    st.session_state["current_topic"] = ""

# --- LOGIN + SIDEBAR SAVED SECTION ---
user_id = get_current_user_id()
st.sidebar.header("💾 Saved Repositories")
if not user_id:
    st.sidebar.info("Log in to save repositories.")
    st.sidebar.button("Log in with Google", on_click=st.login)
else:
    st.sidebar.button("Log out", on_click=st.logout)
    try:
        saved_repos = get_saved_repos(user_id)
        if not saved_repos:
            st.sidebar.info("No saved repos yet.")
        else:
            for r in saved_repos:
                st.sidebar.write(f"**{r['full_name']}**")
                if st.sidebar.button("❌ Remove", key=f"del_{r['full_name']}"):
                    try:
                        delete_repo(r['full_name'], user_id)
                        st.rerun()
                    except Exception as e:
                        st.sidebar.error(f"Delete failed: {e}")
    except Exception as e:
        st.sidebar.error(f"DB Error: {e}")
st.sidebar.divider()

# --- SEARCH FORM ---
with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. python")
    with col2:
        language = st.selectbox(
            "Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"]
        )
    submitted = st.form_submit_button("Search", type="primary")

# --- HANDLE SEARCH (Store in session_state) ---
if submitted and topic:
    with st.spinner("Searching GitHub…"):
        try:
            repos = find_repositories(topic, language=language or None, limit=5)
            st.session_state["repos"] = repos
            st.session_state["current_topic"] = topic
        except ApiError as e:
            st.error(f"❌ API Error: {e}")
            st.session_state["repos"] = []

# --- 2. RENDER RESULTS OUTSIDE THE FORM (C1 FIX) ---
# This block runs on every rerun, so clicking "Save" won't hide the results.
if st.session_state["repos"]:
    st.success(f"Found {len(st.session_state['repos'])} repositories for '{st.session_state['current_topic']}'")
    
    for repo in st.session_state["repos"]:
        st.subheader(f"⭐ {repo.stars:,} · {repo.full_name} · {repo.language}")
        st.write(repo.description or "_No description._")
        st.markdown(f"[Open on GitHub]({repo.url})")

        # SAVE BUTTON (This is a regular button, not a form submit)
        if user_id and st.button("💾 Save this repository", key=f"save_{repo.full_name}"):
            try:
                if save_repo(repo, user_id):
                    st.success("Saved successfully!")
                    st.rerun()
                else:
                    st.info("Already saved!")
            except Exception as e:
                st.error(f"❌ Failed to save: {e}")
        elif not user_id:
            st.caption("🔒 Log in to save this repository.")

        # ISSUES + AI SUMMARY
        issues_error = None
        try:
            repo = attach_issues(repo)
        except ApiError as e:
            issues_error = str(e)  # don't crash the page; report it below
            repo.issues = []
        st.markdown("### 🤖 AI Summary")
        with st.spinner("Generating AI summary…"):
            try:
                result = summarize_repo(repo)
                st.write(result.summary)
            except Exception as e:
                st.error(f"AI Error: {e}")

        st.write("")
        st.write("")

        if issues_error:
            st.warning(f"Couldn't check issues: {issues_error}")
            st.markdown(f"[Browse all open issues on GitHub]({repo.url}/issues)")
        elif repo.issues:
            st.markdown(f"**Verified beginner issues ({len(repo.issues)})**")
            for issue in repo.issues:
                st.markdown(f"- [{issue.title}]({issue.url}) · {issue.comments} comments")
        else:
            st.info("No open beginner issues found. Try browsing the repo's issue page.")
            st.markdown(f"[Browse all open issues on GitHub]({repo.url}/issues)")

        st.divider()