import pytest

from attack_engine.guardrails import (
    AllowlistViolationError,
    assert_target_allowed,
)


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:5000/login",
        "http://127.0.0.1:5001/login",
        "http://localhost:5002/api/audit/results",
    ],
)
def test_allows_default_local_targets(url):
    assert assert_target_allowed(url) == url


@pytest.mark.parametrize(
    "bad_url",
    [
        "https://example.com/login",
        "http://localhost@evil.com:5000/login",        # userinfo spoofing
        "http://evil.com/localhost:5000",              # path trick
        "http://localhost.evil.com:5000/login",        # subdomain trick
        "http://localhost:8080/login",                 # non-allowlisted port
        "https://localhost:5000/login",                # scheme mismatch
        "ftp://localhost:5000/login",                  # forbidden scheme
        "",                                            # empty target
    ],
)
def test_blocks_non_allowlisted_and_spoofed_targets(bad_url):
    with pytest.raises(AllowlistViolationError):
        assert_target_allowed(bad_url)


def test_allows_env_configured_target(monkeypatch):
    monkeypatch.setenv("ALLOWED_TARGET_HOSTS", "https://my-testbed.onrender.com")
    url = "https://my-testbed.onrender.com/login"
    assert assert_target_allowed(url) == url