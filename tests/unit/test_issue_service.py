from unittest.mock import patch
from scout.services.issue_service import attach_issues
from scout.models.repository import Repository, Issue

@patch("scout.services.issue_service.get_good_first_issues")
def test_attach_issues(mock_get_issues, sample_repo):
    mock_get_issues.return_value = [
        Issue("Fix bug", "url", 2, "2026")
    ]
    
    result = attach_issues(sample_repo)
    
    assert len(result.issues) == 1
    assert result.issues[0].title == "Fix bug"
    assert result.has_beginner_issues is True