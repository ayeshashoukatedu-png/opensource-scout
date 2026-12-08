"""OpenSource Scout — Debug Mode."""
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

# Debug sidebar
st.sidebar.write("### Debug Info")
st.sidebar.write(f"Saved repos: {len(st.session_state.get('saved_repos', []))}")

if "saved_repos" not in st.session_state:
    st.session_state.saved_repos = []

with st.form("search_form"):
    topic = st.text_input("Topic", placeholder="e.g. python")
    submitted = st.form_submit_button("Search", type="primary")

if submitted and topic:
    with st.spinner("Searching GitHub..."):
        try:
            # DIRECT CALL - will raise an exception if there's an error
            repos = find_repositories(topic, language=None, limit=5)
            
            st.success(f"API returned {len(repos)} repositories.")
            
            if not repos:
                st.warning("API returned an empty list. This means your GITHUB_TOKEN is invalid or rate-limited.")
                st.stop()
                
        except ApiError as e:
            st.error(f"❌ API Error: {e}")
            st.stop()
        except Exception as e:
            st.error(f"❌ Unexpected Error: {type(e).__name__}: {e}")
            st.stop()

    for repo in repos:
        st.subheader(f"⭐ {repo.stars:,} · {repo.full_name}")
        st.write(repo.description or "_No description._")
        
        # --- SAVE BUTTON ---
        if st.button("💾 Save", key=f"save_{repo.full_name}"):
            st.session_state.saved_repos.append({
                "full_name": repo.full_name,
                "stars": repo.stars,
            })
            st.success(f"Saved! Total: {len(st.session_state.saved_repos)}")
            st.rerun()

        st.divider()

st.header("💾 Saved Repositories")
st.write(f"Count: {len(st.session_state.saved_repos)}")
for r in st.session_state.saved_repos:
    st.write(f"- {r['full_name']}")