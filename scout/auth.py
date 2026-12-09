"""Thin wrapper around Streamlit login so the rest of the app (and tests) stay simple."""
import streamlit as st


def get_current_user_id() -> str | None:
    """Return the logged-in user's stable ID, or None when nobody is logged in."""
    if not getattr(st.user, "is_logged_in", False):
        return None
    return st.user.get("sub") or st.user.get("email") 