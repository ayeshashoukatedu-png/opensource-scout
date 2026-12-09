"""Groq summary that ranks REAL issues and never invents facts."""
import logging
import os

from groq import Groq

from scout.models.repository import Repository, ScoutResult

log = logging.getLogger(__name__)

DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are helping a beginner find their first open-source contribution.

STRICT GROUNDING RULES:
- Summarize ONLY what is stated in the repository metadata and issue titles provided.
- If the description says "None provided on GitHub", state clearly that the repository has no description and DO NOT guess what the project does.
- Never invent features, frameworks, architecture, installation steps, or use cases unless they appear explicitly in the context.
- If the issues list says "None listed", say so honestly and suggest browsing the repo's issue page. Do NOT invent issues.
- Always write in English."""


def _build_prompt_context(repo: Repository) -> str:
    desc = (repo.description or "").strip()
    lang = (repo.language or "").strip() or "Not specified"
    issues = getattr(repo, "issues", None) or []

    desc_line = (
        f"Description: {desc}"
        if desc
        else "Description: None provided on GitHub. Do NOT guess or invent what the project does."
    )
    issue_lines = (
        "\n".join(f"- {issue.title}" for issue in issues[:5])
        if issues
        else "- None listed"
    )

    return (
        f"Repository: {repo.full_name}\n"
        f"Language: {lang}\n"
        f"Stars: {repo.stars}\n"
        f"Open issues: {repo.open_issues}\n"
        f"{desc_line}\n"
        f"Beginner issues:\n{issue_lines}"
    )


def _get_groq_api_key():
    """Read GROQ_API_KEY at call time (env first, then Streamlit secrets)."""
    env_key = os.getenv("GROQ_API_KEY")
    if env_key:
        return env_key
    try:
        from scout.config import get_secret
        return get_secret("GROQ_API_KEY")
    except Exception:
        return None


def summarize_repo(repo: Repository) -> ScoutResult:
    """Return ScoutResult with summary. Never raises."""
    api_key = _get_groq_api_key()
    if not api_key:
        return ScoutResult(repo=repo, summary="AI unavailable (missing GROQ_API_KEY).")

    context = _build_prompt_context(repo)

    try:
        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            model=DEFAULT_GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": context},
            ],
        )
        summary_text = completion.choices[0].message.content or "No summary generated."
        return ScoutResult(repo=repo, summary=summary_text.strip())
    except Exception as e:  # noqa: BLE001
        log.warning("Groq summary failed: %s", e)
        return ScoutResult(repo=repo, summary="AI summary failed. Showing repository info only.")