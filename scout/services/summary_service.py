"""Groq summary that ranks REAL issues (never invents them)."""
import logging

from groq import Groq

from scout.config import GROQ_API_KEY
from scout.models.repository import Repository, ScoutResult

log = logging.getLogger(__name__)

PROMPT = """You are helping a beginner find their first open-source contribution.

IMPORTANT INSTRUCTION: You must ALWAYS write your entire response in English, regardless of the language of the repository description or the issue titles.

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
    if not GROQ_API_KEY:
        return ScoutResult(repo=repo, summary="AI unavailable (missing GROQ_API_KEY).")

    try:
        client = Groq(api_key=GROQ_API_KEY)
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": PROMPT.format(
                        full_name=repo.full_name,
                        description=repo.description or "(no description)",
                        language=repo.language,
                        stars=repo.stars,
                        issues_block=_format_issues(repo),
                    ),
                }
            ],
        )
        summary_text = completion.choices[0].message.content or "No summary generated."
        return ScoutResult(repo=repo, summary=summary_text.strip())
    except Exception as e:  # noqa: BLE001
        log.warning("Groq summary failed: %s", e)
        return ScoutResult(repo=repo, summary="AI summary failed. Showing repository info only.")