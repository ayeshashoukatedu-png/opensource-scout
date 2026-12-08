from unittest.mock import patch, MagicMock
from scout.services.summary_service import summarize_repo
from scout.models.repository import Repository, Issue

@patch("scout.services.summary_service.Groq")
def test_summarize_repo_calls_groq(mock_groq_class):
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

@patch("scout.services.summary_service.Groq")
def test_summarize_repo_handles_empty_issues(mock_groq_class):
    mock_client = MagicMock()
    mock_groq_class.return_value = mock_client
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "Mock AI summary"
    mock_client.chat.completions.create.return_value = mock_response

    repo = Repository("test/repo", "url", "desc", "Python", 10, 5, "2026")
    # No issues attached

    result = summarize_repo(repo)
    # Just assert it returns a valid ScoutResult without crashing.
    assert isinstance(result.summary, str)
