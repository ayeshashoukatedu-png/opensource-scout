"""OpenSource Scout — Streamlit UI (Debug Save)."""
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
st.caption("Find open-source projects and verified beginner issues.")

# --- SESSION STATE INIT ---
if "saved_repos" not in st.session_state:
    st.session_state.saved_repos = []

# --- DEBUG SIDEBAR ---
st.sidebar.write("### Debug Info")
st.sidebar.write(f"Saved repos count: **{len(st.session_state.saved_repos)}**")
if st.session_state.saved_repos:
    for r in st.session_state.saved_repos:
        st.sidebar.write(f"- {r['full_name']}")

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

if submitted and topic:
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

            # --- SAVE BUTTON (with explicit error catching) ---
            save_clicked = st.button("💾 Save this repository", key=f"save_{repo.full_name}")
            if save_clicked:
                try:
                    entry = {
                        "full_name": repo.full_name,
                        "url": repo.url,
                        "description": repo.description or "",
                        "language": repo.language,
                        "stars": repo.stars,
                    }
                    existing = [r["full_name"] for r in st.session_state.saved_repos]
                    if repo.full_name in existing:
                        st.warning(f"⚠️ {repo.full_name} is already saved.")
                    else:
                        st.session_state.saved_repos.append(entry)
                        st.success(f"✅ Saved! Total: {len(st.session_state.saved_repos)}")
                        st.rerun()
                except Exception as e:
                    st.error(f"❌ Save failed: {type(e).__name__}: {e}")

            # Fetch issues + AI summary
            repo = attach_issues(repo)

            st.markdown("### 🤖 AI Summary")
            with st.spinner("Generating AI summary…"):
                try:
                    result = summarize_repo(repo)
                    st.write(result.summary)
                except Exception as e:
                    st.error(f"AI Error: {e}")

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

# --- SAVED SECTION AT BOTTOM ---
st.markdown("---")
st.header("💾 Saved Repositories")
if not st.session_state.saved_repos:
    st.info("No saved repos yet. Click 'Save this repository' above.")
else:
    for repo in st.session_state.saved_repos:
        with st.expander(f"⭐ {repo['stars']:,} · {repo['full_name']} · {repo['language']}"):
            st.write(repo["description"] or "_No description._")
            st.markdown(f"[Open on GitHub]({repo['url']})")
            if st.button("❌ Remove", key=f"del_{repo['full_name']}"):
                st.session_state.saved_repos = [
                    r for r in st.session_state.saved_repos
                    if r["full_name"] != repo["full_name"]
                ]
                st.rerun()