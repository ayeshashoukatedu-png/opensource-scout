"""Saved Repositories Page."""
import sys
from pathlib import Path

# Allow imports from the project root
sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
from scout.database import get_saved_repos, delete_repo

st.set_page_config(page_title="Saved Repos", page_icon="💾")
st.title("💾 Saved Repositories")

saved = get_saved_repos()

if not saved:
    st.info("You haven't saved any repositories yet. Go to the Search page to find some!")
else:
    for repo in saved:
        with st.expander(f"⭐ {repo['stars']:,} · {repo['full_name']} · {repo['language']}"):
            st.write(repo["description"] or "_No description._")
            st.markdown(f"[Open on GitHub]({repo['url']})")
            
            if st.button(f"❌ Remove from Saved", key=f"del_{repo['full_name']}"):
                delete_repo(repo["full_name"])
                st.rerun()