import os
from urllib.parse import urlparse

DEFAULT_ALLOWED_TARGETS = (
    "http://localhost:5000",
    "http://127.0.0.1:5000",
    "http://localhost:5001",
    "http://127.0.0.1:5001",
    "http://localhost:5002",
    "http://127.0.0.1:5002",
)


class AllowlistViolationError(ValueError):
    """Raised when a target URL is not explicitly allowlisted."""


def _parse_origin(url: str) -> tuple[str, str, int]:
    """Return strict (scheme, hostname, port) or raise AllowlistViolationError."""
    if not url or not isinstance(url, str):
        raise AllowlistViolationError("Target URL must be a non-empty string.")

    parsed = urlparse(url.strip())
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https"):
        raise AllowlistViolationError(f"Unsupported scheme: {parsed.scheme!r}")

    # Block userinfo spoofing such as http://localhost@evil.com
    if parsed.username is not None or parsed.password is not None:
        raise AllowlistViolationError("URLs containing credentials/userinfo are forbidden.")

    hostname = (parsed.hostname or "").lower()
    if not hostname:
        raise AllowlistViolationError("Target URL is missing a valid hostname.")

    try:
        port = parsed.port
    except ValueError as exc:
        raise AllowlistViolationError("Target URL has an invalid port.") from exc

    if port is None:
        port = 443 if scheme == "https" else 80

    return (scheme, hostname, port)


def load_allowed_origins(extra_hosts: list[str] | None = None) -> set[tuple[str, str, int]]:
    """Build the set of allowed (scheme, host, port) tuples."""
    raw_entries = list(DEFAULT_ALLOWED_TARGETS)

    env_hosts = os.getenv("ALLOWED_TARGET_HOSTS", "")
    if env_hosts.strip():
        raw_entries.extend(h.strip() for h in env_hosts.split(",") if h.strip())

    if extra_hosts:
        raw_entries.extend(extra_hosts)

    return {_parse_origin(entry) for entry in raw_entries}


def assert_target_allowed(
    target_url: str,
    allowed_origins: set[tuple[str, str, int]] | None = None,
) -> str:
    """Validate target_url against exact (scheme, host, port) allowlist."""
    origin = _parse_origin(target_url)
    allowlist = allowed_origins if allowed_origins is not None else load_allowed_origins()

    if origin not in allowlist:
        raise AllowlistViolationError(
            f"Blocked non-allowlisted target {origin[0]}://{origin[1]}:{origin[2]}"
        )

    return target_url.strip()