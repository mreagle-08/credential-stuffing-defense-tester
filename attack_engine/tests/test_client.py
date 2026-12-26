import pytest

from attack_engine.client import KillSwitchTriggeredError, SafeAuthClient
from attack_engine.guardrails import AllowlistViolationError


class DummyResponse:
    def __init__(self, status_code: int, text: str = "Invalid credentials", headers: dict | None = None):
        self.status_code = status_code
        self.text = text
        self.content = text.encode("utf-8")
        self.headers = headers or {}


def test_rejects_non_allowlisted_base_url_before_sending():
    with pytest.raises(AllowlistViolationError):
        SafeAuthClient("https://example.com")


def test_post_login_enforces_no_redirects_and_attaches_run_id(monkeypatch):
    captured = {}

    def fake_post(url, data, headers, timeout, allow_redirects):
        captured["url"] = url
        captured["data"] = data
        captured["headers"] = headers
        captured["timeout"] = timeout
        captured["allow_redirects"] = allow_redirects
        return DummyResponse(401, "Invalid credentials")

    client = SafeAuthClient("http://localhost:5000", run_id="run-123")
    monkeypatch.setattr(client.session, "post", fake_post)

    result = client.post_login("alice", "wrongpass")

    assert captured["url"] == "http://localhost:5000/login"
    assert captured["allow_redirects"] is False
    assert captured["headers"]["X-Audit-Run-Id"] == "run-123"
    assert result.status_code == 401
    assert result.run_id == "run-123"
    assert result.body_length == len("Invalid credentials")


@pytest.mark.parametrize("status_code", [423, 429])
def test_unexpected_block_triggers_kill_switch(monkeypatch, status_code):
    client = SafeAuthClient("http://127.0.0.1:5001", run_id="run-abort")
    monkeypatch.setattr(
        client.session,
        "post",
        lambda *args, **kwargs: DummyResponse(status_code, "Blocked"),
    )

    with pytest.raises(KillSwitchTriggeredError):
        client.post_login("alice", "wrongpass", expect_block=False)


@pytest.mark.parametrize("status_code", [423, 429])
def test_expected_block_returns_result_without_aborting(monkeypatch, status_code):
    client = SafeAuthClient("http://127.0.0.1:5002", run_id="run-expected")
    monkeypatch.setattr(
        client.session,
        "post",
        lambda *args, **kwargs: DummyResponse(status_code, "Blocked", {"Retry-After": "60"}),
    )

    result = client.post_login("alice", "wrongpass", expect_block=True)
    assert result.status_code == status_code
    assert result.headers["Retry-After"] == "60"