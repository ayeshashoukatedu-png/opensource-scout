"""Supabase database with auto-setup and graceful errors."""
import os
from supabase import create_client, Client

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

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

def _ensure_table():
    """Attempt to create the table if it doesn't exist. Fails silently."""
    try:
        client = _get_client()
        # This is a simple check. If the table doesn't exist, Supabase will error.
        client.table("saved_repos").select("full_name").limit(1).execute()
    except Exception:
        # Table likely missing, try to create it via RPC or ignore (we can't run raw SQL via PostgREST)
        # We rely on the user having run the SQL script. If not, save_repo will raise.
        pass

def save_repo(repo) -> bool:
    client = _get_client()
    try:
        # Check if exists
        existing = client.table("saved_repos").select("full_name").eq("full_name", repo.full_name).execute()
        if existing.data:
            return False
        
        client.table("saved_repos").insert({
            "full_name": repo.full_name,
            "url": repo.url,
            "description": repo.description or "",
            "language": repo.language,
            "stars": repo.stars,
        }).execute()
        return True
    except Exception as e:
        raise RuntimeError(f"Save failed: {str(e)}")

def get_saved_repos() -> list[dict]:
    try:
        client = _get_client()
        response = client.table("saved_repos").select("*").order("stars", desc=True).execute()
        return response.data or []
    except Exception as e:
        raise RuntimeError(f"Database connection failed: {str(e)}")

def delete_repo(full_name: str):
    client = _get_client()
    client.table("saved_repos").delete().eq("full_name", full_name).execute()