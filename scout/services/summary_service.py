"""Groq summary that ranks REAL issues and never invents facts."""
import logging

from groq import Groq

from scout.config import GROQ_API_KEY, DEFAULT_GROQ_MODEL
from scout.models.repository import Repository, ScoutResult

log = logging.getLogger(__name__)


PROMPT = """You are helping a beginner find their first open-source contribution.

IMPORTANT INSTRUCTION: You must ALWAYS write your entire response in English, regardless of the language of the repository description or the issue titles.

GROUNDING RULES (strict):
- Summarize ONLY what is stated in the repository metadata and issue titles provided below.
- If Description says "None provided on GitHub", state clearly that the repository has no description and DO NOT guess what the project does. Limit your remarks to the repo name, language, stats, or listed issues.
- Never invent features, frameworks, architecture, installation steps, or use cases unless they appear explicitly in the context below.
- If the issues list says "None listed", say so honestly and suggest browsing the repo's issue page. Do NOT invent issues.

{context}

Task:
1. In 2 sentences, explain what this repo does, based ONLY on the context above.
2. Pick the best 1-2 issues from the list above for a beginner and explain why in one sentence each.
   Only reference issues from the list. Do NOT invent issues.
"""


def _build_grounding_context(repo: Repository) -> str:
    """Build strictly factual context from Repository fields without inventing details."""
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
        f"Primary language: {lang}\n"
        f"Stars: {repo.stars}\n"
        f"Open issues count: {repo.open_issues}\n"
        f"{desc_line}\n"
        f"Sample beginner issues:\n{issue_lines}"
    )


def summarize_repo(repo: Repository) -> ScoutResult:
    """Return ScoutResult with summary. Never raises."""
    if not GROQ_API_KEY:
        return ScoutResult(repo=repo, summary="AI unavailable (missing GROQ_API_KEY).")

    context = _build_grounding_context(repo)

    try:
        client = Groq(api_key=GROQ_API_KEY)
        completion = client.chat.completions.create(
            model=DEFAULT_GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": PROMPT.format(context=context),
                }
            ],
        )
        summary_text = completion.choices[0].message.content or "No summary generated."
        return ScoutResult(repo=repo, summary=summary_text.strip())
    except Exception as e:  # noqa: BLE001
        log.warning("Groq summary failed: %s", e)
        return ScoutResult(repo=repo, summary="AI summary failed. Showing repository info only.")