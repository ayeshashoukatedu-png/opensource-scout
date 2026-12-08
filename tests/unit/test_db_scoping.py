"""Behavioural tests: saved repositories must be isolated per user_id.

Uses a small in-memory fake of the Supabase query builder, so the tests check what
each user can actually see/delete, not just which methods were called.
"""
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from scout import db
from scout.models.repository import Repository


class FakeQuery:
    def __init__(self, rows):
        self._rows = rows
        self._op = "select"
        self._filters = []
        self._payload = None
        self._order = None

    def select(self, _cols="*"):
        self._op = "select"
        return self

    def insert(self, payload):
        self._op, self._payload = "insert", payload
        return self

    def delete(self):
        self._op = "delete"
        return self

    def eq(self, column, value):
        self._filters.append((column, value))
        return self

    def order(self, column, desc=False):
        self._order = (column, desc)
        return self

    def _matches(self, row):
        return all(row.get(c) == v for c, v in self._filters)

    def execute(self):
        if self._op == "insert":
            self._rows.append(dict(self._payload))
            return SimpleNamespace(data=[self._payload])
        if self._op == "delete":
            gone = [r for r in self._rows if self._matches(r)]
            self._rows[:] = [r for r in self._rows if not self._matches(r)]
            return SimpleNamespace(data=gone)
        data = [dict(r) for r in self._rows if self._matches(r)]
        if self._order:
            column, desc = self._order
            data.sort(key=lambda r: r.get(column, 0), reverse=desc)
        return SimpleNamespace(data=data)


class FakeSupabase:
    def __init__(self):
        self.rows = []

    def table(self, _name):
        return FakeQuery(self.rows)


@pytest.fixture
def fake_db():
    client = FakeSupabase()
    with patch.object(db, "_get_client", return_value=client):
        yield client


def make_repo(name="octo/repo", stars=10):
    return Repository(name, f"https://github.com/{name}", "desc", "Python", stars, 1, "2026")


def test_user_only_sees_own_saved_repos(fake_db):
    db.save_repo(make_repo("a/one"), "user-A")
    db.save_repo(make_repo("b/two"), "user-B")

    assert [r["full_name"] for r in db.get_saved_repos("user-A")] == ["a/one"]
    assert [r["full_name"] for r in db.get_saved_repos("user-B")] == ["b/two"]
    assert db.get_saved_repos("user-C") == []


def test_user_cannot_delete_another_users_repo(fake_db):
    db.save_repo(make_repo("shared/repo"), "user-A")

    db.delete_repo("shared/repo", "user-B")  # wrong owner: must be a no-op

    assert [r["full_name"] for r in db.get_saved_repos("user-A")] == ["shared/repo"]


def test_user_can_delete_own_repo(fake_db):
    db.save_repo(make_repo("a/one"), "user-A")
    db.delete_repo("a/one", "user-A")
    assert db.get_saved_repos("user-A") == []


def test_two_users_can_save_the_same_repo(fake_db):
    assert db.save_repo(make_repo("popular/repo"), "user-A") is True
    assert db.save_repo(make_repo("popular/repo"), "user-B") is True


def test_same_user_saving_twice_returns_false(fake_db):
    assert db.save_repo(make_repo("a/one"), "user-A") is True
    assert db.save_repo(make_repo("a/one"), "user-A") is False
    assert len(db.get_saved_repos("user-A")) == 1


def test_saved_rows_are_stored_with_their_owner(fake_db):
    db.save_repo(make_repo("a/one"), "user-A")
    assert fake_db.rows[0]["user_id"] == "user-A"
