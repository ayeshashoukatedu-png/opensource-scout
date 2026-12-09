"""UI tests for the login-gated Save flow (Streamlit AppTest, everything external mocked)."""
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from scout.clients.base import ApiError
from scout.models.repository import Repository, ScoutResult

APP_PATH = str(Path(__file__).parent.parent.parent / "ui" / "app.py")


def _repos():
    return [
        Repository(f"octo/{n}", f"https://github.com/octo/{n}", "desc", "Python", 10, 1, "2026")
        for n in ("alpha", "beta")
    ]


@pytest.fixture
def run_app():
    """Return a function that renders the app as `user_id` (None = logged out)."""
    stack = ExitStack()

    def _run(user_id, attach_side_effect=lambda r: r):
        mocks = {
            "save": MagicMock(return_value=True),
            "list": MagicMock(return_value=[]),
            "delete": MagicMock(),
        }
        stack.enter_context(patch("scout.auth.get_current_user_id", return_value=user_id))
        stack.enter_context(patch("scout.services.search_service.find_repositories", return_value=_repos()))
        stack.enter_context(patch("scout.services.issue_service.attach_issues", side_effect=attach_side_effect))
        stack.enter_context(
            patch("scout.services.summary_service.summarize_repo",
                side_effect=lambda r: ScoutResult(repo=r, summary="summary"))
        )
        stack.enter_context(patch("scout.db.save_repo", mocks["save"]))
        stack.enter_context(patch("scout.db.get_saved_repos", mocks["list"]))
        stack.enter_context(patch("scout.db.delete_repo", mocks["delete"]))

        at = AppTest.from_file(APP_PATH, default_timeout=30)
        at.run()
        at.text_input[0].set_value("python")
        _button(at, "Search").click().run()
        return at, mocks

    yield _run
    stack.close()


def _button(at, label_start):
    return next(b for b in at.button if b.label.startswith(label_start))


def _save_buttons(at):
    return [b for b in at.button if b.label.startswith("💾")]


def test_logged_out_user_sees_login_and_no_save_buttons(run_app):
    at, mocks = run_app(None)

    assert not at.exception
    assert len(at.subheader) == 2                      # search results still shown
    assert _save_buttons(at) == []
    assert any(b.label.startswith("Log in") for b in at.button)
    mocks["list"].assert_not_called()                  # no DB read without a user


def test_logged_in_save_passes_user_id_and_keeps_results(run_app):
    at, mocks = run_app("google-sub-123")

    buttons = _save_buttons(at)
    assert len(buttons) == 2
    buttons[0].click().run()

    assert not at.exception
    mocks["save"].assert_called_once()
    saved_repo, saved_user = mocks["save"].call_args.args
    assert saved_repo.full_name == "octo/alpha"
    assert saved_user == "google-sub-123"
    assert len(at.subheader) == 2                      # results survive the rerun (C1/C2)


def test_logged_in_sidebar_loads_only_that_users_saves(run_app):
    _at, mocks = run_app("google-sub-123")

    assert mocks["list"].call_count >= 1
    assert all(c.args == ("google-sub-123",) for c in mocks["list"].call_args_list)


def test_issue_fetch_failure_does_not_crash_page_or_claim_no_issues(run_app):
    # Clear cache to ensure fresh call for this specific failure case
    st.cache_data.clear()

    def fail_for_beta(repo):
        if repo.full_name == "octo/beta":
            raise ApiError("GitHub rate limit exceeded.")
        return repo

    at, _ = run_app("google-sub-123", attach_side_effect=fail_for_beta)

    assert not at.exception                                       # page still renders
    assert len(at.subheader) == 2                                 # both repos are drawn
    warnings = [w.value for w in at.warning]
    assert any("Couldn't check issues" in w for w in warnings)    # error is reported...
    # ...and only the repo that worked says "No open beginner issues found"
    no_issue_msgs = [i.value for i in at.info if "No open beginner issues" in i.value]
    assert len(no_issue_msgs) == 1