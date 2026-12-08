"""Supabase database for saving repositories."""
import os
from supabase import create_client, Client

# Read from environment/Streamlit secrets
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Fallback to Streamlit secrets if not in env
try:
    import streamlit as st
    if not SUPABASE_URL:
        SUPABASE_URL = st.secrets.get("SUPABASE_URL")
    if not SUPABASE_KEY:
        SUPABASE_KEY = st.secrets.get("SUPABASE_KEY")
except Exception:
    pass

def _get_client() -> Client:
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in Secrets.")
    return create_client(SUPABASE_URL, SUPABASE_KEY)

def save_repo(repo) -> bool:
    """Save a repo to Supabase. Returns True if new, False if already exists."""
    client = _get_client()
    
    # Check if already saved
    existing = client.table("saved_repos").select("full_name").eq("full_name", repo.full_name).execute()
    if existing.data:
        return False
    
    # Insert new
    client.table("saved_repos").insert({
        "full_name": repo.full_name,
        "url": repo.url,
        "description": repo.description or "",
        "language": repo.language,
        "stars": repo.stars,
    }).execute()
    return True

def get_saved_repos() -> list[dict]:
    """Retrieve all saved repos from Supabase."""
    client = _get_client()
    response = client.table("saved_repos").select("*").order("stars", desc=True).execute()
    return response.data or []

def delete_repo(full_name: str):
    """Remove a repo from Supabase."""
    client = _get_client()
    client.table("saved_repos").delete().eq("full_name", full_name).execute()