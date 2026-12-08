"""Temporary session-based storage for saved repositories."""
import streamlit as st

def init_db():
    """Initialize session state if it doesn't exist."""
    if "saved_repos" not in st.session_state:
        st.session_state.saved_repos = []

def save_repo(repo) -> bool:
    """Save a repo to session state."""
    init_db()
    # Check if already saved
    for saved in st.session_state.saved_repos:
        if saved["full_name"] == repo.full_name:
            return False
    
    st.session_state.saved_repos.append({
        "full_name": repo.full_name,
        "url": repo.url,
        "description": repo.description,
        "language": repo.language,
        "stars": repo.stars,
    })
    return True

def get_saved_repos() -> list[dict]:
    """Retrieve saved repos from session state."""
    init_db()
    return st.session_state.saved_repos

def delete_repo(full_name: str):
    """Remove a repo from session state."""
    init_db()
    st.session_state.saved_repos = [
        r for r in st.session_state.saved_repos if r["full_name"] != full_name
    ]