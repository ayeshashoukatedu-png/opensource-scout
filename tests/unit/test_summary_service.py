from unittest.mock import MagicMock, patch

from scout.models.repository import Issue, Repository
from scout.services.summary_service import summarize_repo


@patch("scout.services.summary_service.Groq")
def test_summarize_repo_calls_groq(mock_groq_class, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "dummy")
    mock_client = MagicMock()
    mock_groq_class.return_value = mock_client
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "Mock AI summary"
    mock_client.chat.completions.create.return_value = mock_response

    repo = Repository("test/repo", "url", "desc", "Python", 10, 5, "2026")
    repo.issues = [Issue("Fix the bug", "url", 1, "2026")]

    result = summarize_repo(repo)
    assert result.summary == "Mock AI summary"
    mock_client.chat.completions.create.assert_called_once()


@patch("scout.services.summary_service.Groq")
def test_summarize_repo_handles_empty_issues(mock_groq_class, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "dummy")
    mock_client = MagicMock()
    mock_groq_class.return_value = mock_client
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "Mock AI summary"
    mock_client.chat.completions.create.return_value = mock_response

    repo = Repository("test/repo", "url", "desc", "Python", 10, 5, "2026")

    result = summarize_repo(repo)
    assert isinstance(result.summary, str)


@patch("scout.services.summary_service.Groq")
def test_summarize_repo_grounds_blank_description(mock_groq_class, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "dummy")

    mock_client = MagicMock()
    mock_groq_class.return_value = mock_client
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "No description provided on GitHub."
    mock_client.chat.completions.create.return_value = mock_response

    repo = Repository(
        full_name="org/blank-repo",
        url="https://github.com/org/blank-repo",
        description="",
        language="Python",
        stars=12,
        open_issues=1,
        pushed_at="2026-12-01T00:00:00Z",
        issues=[],
    )

    result = summarize_repo(repo)

    assert "No description provided" in result.summary
    create_kwargs = mock_client.chat.completions.create.call_args.kwargs
    messages = create_kwargs.get("messages", [])
    prompt_text = " ".join(m.get("content", "") for m in messages)

    # Grounding must be in the prompt
    assert "None provided on GitHub" in prompt_text
    assert "do not guess" in prompt_text.lower()