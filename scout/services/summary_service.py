"""Gemini summary that ranks REAL issues (never invents them)."""
import logging

from scout.config import GEMINI_API_KEY, GEMINI_MODEL
from scout.models.repository import Repository, ScoutResult

log = logging.getLogger(__name__)

PROMPT = """You are helping a beginner find their first open-source contribution.

Repository: {full_name}
Description: {description}
Language: {language}
Stars: {stars}

Here are REAL open issues labeled "good first issue":
{issues_block}

Task:
1. In 2 sentences, explain what this repo does.
2. Pick the best 1-2 issues from the list above for a beginner and explain why in one sentence each.
Only reference issues from the list. Do NOT invent issues.
If the issue list is empty, say so honestly and suggest browsing the repo's issues page.
"""


def _format_issues(repo: Repository) -> str:
    if not repo.issues:
        return "(none found)"
    return "\n".join(f"- {i.title} ({i.comments} comments) {i.url}" for i in repo.issues)


def summarize_repo(repo: Repository) -> ScoutResult:
    """Return ScoutResult with summary. Never raises."""
    if not GEMINI_API_KEY:
        return ScoutResult(repo=repo, summary="AI unavailable (missing GEMINI_API_KEY).")

    try:
        from google import genai
        from google.genai import types

        # Force the client to use the API key directly and the standard endpoint
        client = genai.Client(
            api_key=GEMINI_API_KEY,
            vertexai=False, # Explicitly disable Vertex AI routing
        )
        
        resp = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=PROMPT.format(
                full_name=repo.full_name,
                description=repo.description or "(no description)",
                language=repo.language,
                stars=repo.stars,
                issues_block=_format_issues(repo),
            ),
        )
        summary_text = resp.text or "No summary generated."
        return ScoutResult(repo=repo, summary=summary_text.strip())
    except Exception as e:  # noqa: BLE001
        log.warning("Gemini summary failed: %s", e)
        return ScoutResult(repo=repo, summary="AI summary failed. Showing repository info only.")