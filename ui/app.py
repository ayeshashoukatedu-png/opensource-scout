"""OpenSource Scout — Streamlit UI."""
import sys
import time
from dataclasses import asdict
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.clients.base import ApiError
from scout.db import delete_repo, get_saved_repos, save_repo
from scout.logging_config import configure_logging
from scout.models.repository import Issue, Repository
from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo
from ui.components.repo_card import render_repo_card

configure_logging()

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")
st.caption("Find active open-source projects and verified beginner issues.")

SEARCH_COOLDOWN_SECONDS = 3.0

st.session_state.setdefault("search_repos", [])
st.session_state.setdefault("search_error", None)
st.session_state.setdefault("last_search_ts", 0.0)
st.session_state.setdefault("status_banner", None)
st.session_state.setdefault("has_searched", False)


@st.cache_data(ttl=600, show_spinner=False)
def _cached_search_and_enrich(topic: str, language: str | None, limit: int = 5) -> list[dict]:
    """Cache serializable dicts (avoids Streamlit hash_funcs recursion issues)."""
    repos = find_repositories(topic, language=language, limit=limit)
    enriched: list[dict] = []
    for repo in repos:
        # Attach verified issues BEFORE generating AI summary so the prompt sees them
        repo = attach_issues(repo, limit=5)
        result = summarize_repo(repo)
        enriched.append(
            {
                "repo": asdict(repo),
                "summary": result.summary,
            }
        )
    return enriched


def _hydrate_repo(repo_dict: dict) -> Repository:
    raw_issues = repo_dict.get("issues", [])
    issues = [Issue(**i) for i in raw_issues]
    data = {k: v for k, v in repo_dict.items() if k != "issues"}
    return Repository(**data, issues=issues)


def _handle_save(repo: Repository) -> None:
    try:
        if save_repo(repo):
            st.session_state["status_banner"] = ("success", f"Saved {repo.full_name}!")
        else:
            st.session_state["status_banner"] = ("info", f"{repo.full_name} is already saved.")
        st.rerun()
    except Exception as exc:  # noqa: BLE001
        st.error(f"❌ Failed to save: {exc}")


# --- SIDEBAR: SAVED REPOSITORIES ---
st.sidebar.header("💾 Saved Repositories")
try:
    saved_repos = get_saved_repos()
    if not saved_repos:
        st.sidebar.info("No saved repos yet.")
    else:
        for r in saved_repos:
            st.sidebar.markdown(f"**[{r['full_name']}]({r.get('url', '#')})** · ⭐ {r.get('stars', 0):,}")
            if st.sidebar.button("❌ Remove", key=f"del_{r['full_name']}"):
                try:
                    delete_repo(r["full_name"])
                    st.session_state["status_banner"] = ("info", f"Removed {r['full_name']}.")
                    st.rerun()
                except Exception as exc:  # noqa: BLE001
                    st.sidebar.error(f"Delete failed: {exc}")
except Exception as exc:  # noqa: BLE001
    st.sidebar.error(f"DB Error: {exc}")
st.sidebar.divider()

if st.session_state["status_banner"]:
    level, message = st.session_state.pop("status_banner")
    if level == "success":
        st.success(message)
    elif level == "info":
        st.info(message)

# --- SEARCH FORM ---
with st.form("search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Topic", placeholder="e.g. machine learning, web, cli")
    with col2:
        language = st.selectbox(
            "Language", ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java"]
        )
    submitted = st.form_submit_button("Search", type="primary")

if submitted:
    clean_topic = (topic or "").strip()
    now = time.monotonic()
    if not clean_topic:
        st.session_state["search_repos"] = []
        st.session_state["search_error"] = ("warning", "Please enter a topic to search.")
    elif now - st.session_state["last_search_ts"] < SEARCH_COOLDOWN_SECONDS:
        st.session_state["search_error"] = (
            "warning",
            "Please wait a couple of seconds between searches.",
        )
    else:
        st.session_state["last_search_ts"] = now
        st.session_state["search_error"] = None
        st.session_state["has_searched"] = True
        with st.spinner("Searching GitHub and analyzing beginner issues…"):
            try:
                st.session_state["search_repos"] = _cached_search_and_enrich(
                    clean_topic, language or None, limit=5
                )
            except ApiError as exc:
                st.session_state["search_repos"] = []
                st.session_state["search_error"] = ("error", f"❌ API Error: {exc}")

if st.session_state["search_error"]:
    kind, msg = st.session_state["search_error"]
    if kind == "error":
        st.error(msg)
    else:
        st.warning(msg)

entries = st.session_state["search_repos"]
if st.session_state["has_searched"] and not st.session_state["search_error"] and not entries:
    st.warning("No active repositories found. Try another topic or language.")
elif entries:
    st.success(f"Found {len(entries)} active repositories")
    for entry in entries:
        repo_obj = _hydrate_repo(entry["repo"])
        render_repo_card(repo_obj, entry["summary"], _handle_save)