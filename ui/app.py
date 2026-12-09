"""OpenSource Scout — Final Version with Error Handling, State, Caching, and Safe Rendering."""
import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.auth import get_current_user_id
from scout.clients.base import ApiError
from scout.db import delete_repo, get_saved_repos, save_repo
from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo

log = logging.getLogger(__name__)

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")
st.caption("Find open-source projects and verified beginner issues.")


# --- S2: Safe rendering helpers ---
def _escape_md(text: str | None) -> str:
    """Escape Markdown syntax characters so untrusted strings cannot inject links or formatting."""
    if not text:
        return ""
    escaped = text
    for ch in ("\\", "`", "*", "_", "{", "}", "[", "]", "(", ")", "#", "+", "-", "!", "|"):
        escaped = escaped.replace(ch, f"\\{ch}")
    return escaped


def _safe_http_url(url: str | None) -> str | None:
    """Allow only http/https URLs for clickable links."""
    if not url:
        return None
    stripped = url.strip()
    if stripped.startswith(("https://", "http://")):
        return stripped
    return None


# --- CACHED API CALLS ---
@st.cache_data(ttl=600, show_spinner=False)
def cached_search(topic: str, language: str | None, limit: int = 5):
    """Cache GitHub search results for 10 minutes."""
    return find_repositories(topic, language=language, limit=limit)


@st.cache_data(ttl=600, show_spinner=False)
def cached_issues(repo_full_name: str, repo_dict: dict):
    """Cache issues for 10 min. Takes a dict so Streamlit can hash it."""
    from scout.models.repository import Repository
    repo = Repository(**{k: v for k, v in repo_dict.items() if k != "issues"})
    return attach_issues(repo).issues


@st.cache_data(ttl=3600, show_spinner=False)
def cached_summary(repo_dict: dict):
    """Cache AI summary for 1 hour."""
    from scout.models.repository import Issue, Repository
    issues = [Issue(**i) for i in repo_dict.get("issues", [])]
    repo = Repository(**{k: v for k, v in repo_dict.items() if k != "issues"}, issues=issues)
    return summarize_repo(repo)


# --- 1. INITIALIZE SESSION STATE ---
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
                st.sidebar.write(f"**{_escape_md(r['full_name'])}**")
                if st.sidebar.button("❌ Remove", key=f"del_{r['full_name']}"):
                    try:
                        delete_repo(r["full_name"], user_id)
                        st.rerun()
                    except Exception:
                        log.exception("Failed to delete repo %s for user %s", r["full_name"], user_id)
                        st.sidebar.error("Could not delete. Please try again.")
    except Exception:
        log.exception("Failed to load saved repos for user %s", user_id)
        st.sidebar.error("Could not load saved repositories. Please try again.")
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


# --- HANDLE SEARCH ---
if submitted and topic:
    with st.spinner("Searching GitHub…"):
        try:
            repos = cached_search(topic, language or None, limit=5)
            st.session_state["repos"] = repos
            st.session_state["current_topic"] = topic
        except ApiError as e:
            log.warning("Search API error: %s", e)
            st.error(f"❌ API Error: {_escape_md(str(e))}")
            st.session_state["repos"] = []


# --- RENDER RESULTS ---
if st.session_state["repos"]:
    safe_topic = _escape_md(st.session_state["current_topic"])
    st.success(
        f"Found {len(st.session_state['repos'])} repositories for '{safe_topic}'"
    )

    for repo in st.session_state["repos"]:
        safe_name = _escape_md(repo.full_name)
        safe_lang = _escape_md(repo.language) or "Unknown"
        st.subheader(f"⭐ {repo.stars:,} · {safe_name} · {safe_lang}")

        # S2: Render description as plain text so Markdown/HTML is never interpreted
        st.text(repo.description or "No description.")

        safe_repo_url = _safe_http_url(repo.url)
        if safe_repo_url:
            st.markdown(f"[Open on GitHub]({safe_repo_url})")

        if user_id and st.button("💾 Save this repository", key=f"save_{repo.full_name}"):
            try:
                if save_repo(repo, user_id):
                    st.success("Saved successfully!")
                    st.rerun()
                else:
                    st.info("Already saved!")
            except Exception:
                log.exception("Failed to save repo %s for user %s", repo.full_name, user_id)
                st.error("❌ Could not save. Please try again.")
        elif not user_id:
            st.caption("🔒 Log in to save this repository.")

        repo_dict = {
            "full_name": repo.full_name,
            "url": repo.url,
            "description": repo.description or "",
            "language": repo.language or "",
            "stars": repo.stars,
            "open_issues": repo.open_issues,
            "pushed_at": repo.pushed_at,
            "issues": [],
        }

        issues_error = None
        try:
            repo.issues = cached_issues(repo.full_name, repo_dict)
            repo_dict["issues"] = [
                {"title": i.title, "url": i.url, "comments": i.comments, "created_at": i.created_at}
                for i in repo.issues
            ]
        except ApiError as e:
            issues_error = str(e)
            repo.issues = []
            st.warning(f"Couldn't check issues: {issues_error}")
            if safe_repo_url:
                st.markdown(f"[Browse all open issues on GitHub]({safe_repo_url}/issues)")
        except Exception:
            log.exception("Failed to fetch issues for %s", repo.full_name)
            issues_error = "unknown"
            repo.issues = []
            st.warning("Couldn't check issues right now. Please try again.")
            if safe_repo_url:
                st.markdown(f"[Browse all open issues on GitHub]({safe_repo_url}/issues)")

        st.markdown("### 🤖 AI Summary")
        with st.spinner("Generating AI summary…"):
            try:
                result = cached_summary(repo_dict)
                st.write(result.summary)
            except Exception:
                log.exception("Failed to generate summary for %s", repo.full_name)
                st.error("🤖 Could not generate AI summary. Please try again later.")

        st.write("")
        st.write("")

        if not issues_error:
            if repo.issues:
                st.markdown(f"**Verified beginner issues ({len(repo.issues)})**")
                for issue in repo.issues:
                    safe_title = _escape_md(issue.title)
                    safe_issue_url = _safe_http_url(issue.url)
                    if safe_issue_url:
                        st.markdown(
                            f"- [{safe_title}]({safe_issue_url}) · {issue.comments} comments"
                        )
                    else:
                        st.markdown(f"- {safe_title} · {issue.comments} comments")
            else:
                st.info("No open beginner issues found. Try browsing the repo's issue page.")
                if safe_repo_url:
                    st.markdown(f"[Browse all open issues on GitHub]({safe_repo_url}/issues)")

        st.divider()