"""integration test ของชั้น repository กับ SQLite จริง"""

import sqlite3

import pytest

from app.repository import Link


def make_link(code: str = "Ab12Cd", url: str = "https://example.com") -> Link:
    return Link(code=code, url=url, clicks=0, created_at="2026-01-01T00:00:00+00:00")


def test_add_then_get_returns_same_link(repo):
    link = make_link()
    repo.add(link)
    assert repo.get("Ab12Cd") == link


def test_get_unknown_code_returns_none(repo):
    assert repo.get("nope00") is None


def test_increment_clicks(repo):
    repo.add(make_link())
    repo.increment_clicks("Ab12Cd")
    repo.increment_clicks("Ab12Cd")
    assert repo.get("Ab12Cd").clicks == 2


def test_ping_fails_when_database_is_broken(repo, tmp_path):
    repo.path = str(tmp_path)
    with pytest.raises(sqlite3.Error):
        repo.ping()
