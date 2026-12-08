"""OpenSource Scout — Streamlit UI."""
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

# Initialize saved list in session state
if "saved" not in st.session_state:
    st.session_state.saved = []

with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. artificial intelligence, python")
    with col2:
        language = st.selectbox(
            "Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"]
        )
    submitted = st.form_submit_button("Search", type="primary")

# --- MAIN SEARCH RESULTS ---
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

            # Save button
            if st.button("💾 Save this repository", key=f"save_{repo.full_name}"):
                # Check if already saved
                if any(r["full_name"] == repo.full_name for r in st.session_state.saved):
                    st.info("Already saved!")
                else:
                    st.session_state.saved.append({
                        "full_name": repo.full_name,
                        "url": repo.url,
                        "description": repo.description,
                        "language": repo.language,
                        "stars": repo.stars,
                    })
                    st.success("Saved! Look at the bottom of the page.")

            repo = attach_issues(repo)

            st.markdown("### 🤖 AI Summary")
            with st.spinner("Generating AI summary…"):
                result = summarize_repo(repo)
                st.write(result.summary)

            st.divider()

# --- SAVED SECTION (ALWAYS VISIBLE AT THE BOTTOM) ---
st.markdown("---")
st.header("💾 Saved Repositories")
if not st.session_state.saved:
    st.info("No saved repositories yet. Click 'Save this repository' on any result above.")
else:
    for saved_repo in st.session_state.saved:
        with st.expander(f"⭐ {saved_repo['stars']:,} · {saved_repo['full_name']} · {saved_repo['language']}"):
            st.write(saved_repo["description"] or "_No description._")
            st.markdown(f"[Open on GitHub]({saved_repo['url']})")
            # Optional remove button
            if st.button("❌ Remove", key=f"remove_{saved_repo['full_name']}"):
                st.session_state.saved = [
                    r for r in st.session_state.saved if r["full_name"] != saved_repo["full_name"]
                ]
                st.rerun()