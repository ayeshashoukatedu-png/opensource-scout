---
name: Bug Report
about: Report a broken behavior, API/database error, or UI/test issue in OpenSource Scout
title: "[Bug]: "
labels: ["bug"]
assignees: ""
---

## Summary
A clear, concise description of what went wrong.

## Expected Behavior
What should happen instead (for example: search results stay visible after saving a repo, beginner issues load before AI summarization, or rate-limit errors surface clearly).

## Actual Behavior
What happened instead.

## Steps to Reproduce
1. Go to `ui/app.py` (or run `pytest` / `ruff check .`).
2. Enter a topic and select a language (if applicable).
3. Click **Search** or **Save this repository**.
4. Observe the error or unexpected output.

## Environment Details
- **Python version:** (e.g., 3.10 / 3.11 / 3.12)
- **OS / Platform:** (e.g., Linux, Windows, macOS, Streamlit Community Cloud, GitHub Codespaces)
- **Branch or commit:** (e.g., `main` at commit hash)
- **Relevant configuration:** (mention if `GITHUB_TOKEN`, `GROQ_API_KEY`, `SUPABASE_URL`, or `SUPABASE_KEY` are set, without pasting actual secrets)

## Logs or Traceback
Paste relevant error messages, HTTP status codes (`401`, `403`, `422`, `429`, `5xx`), or tracebacks here (redact any tokens or keys).

## Additional Context
Add any extra context, screenshots, or links to related issues.