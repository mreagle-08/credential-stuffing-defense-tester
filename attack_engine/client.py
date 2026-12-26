from dataclasses import dataclass
import time
import uuid
import requests

from attack_engine.guardrails import assert_target_allowed


class KillSwitchTriggeredError(RuntimeError):
    """Raised when an unexpected 423 (lockout) or 429 (rate limit) aborts a run."""


@dataclass(frozen=True)
class LoginProbeResult:
    url: str
    status_code: int
    elapsed_ms: float
    body: str
    body_length: int
    headers: dict[str, str]
    run_id: str


class SafeAuthClient:
    """Allowlist-enforced HTTP client for the synthetic login testbed."""

    def __init__(
        self,
        base_url: str,
        run_id: str | None = None,
        timeout: float = 5.0,
        allowed_origins: set[tuple[str, str, int]] | None = None,
    ) -> None:
        self.allowed_origins = allowed_origins
        self.base_url = assert_target_allowed(base_url, allowed_origins).rstrip("/")
        self.run_id = run_id or str(uuid.uuid4())
        self.timeout = timeout
        self.session = requests.Session()

    def post_login(
        self,
        username: str,
        password: str,
        extra_fields: dict[str, str] | None = None,
        expect_block: bool = False,
    ) -> LoginProbeResult:
        url = assert_target_allowed(f"{self.base_url}/login", self.allowed_origins)

        payload = {"username": username, "password": password}
        if extra_fields:
            payload.update(extra_fields)

        headers = {"X-Audit-Run-Id": self.run_id}

        start = time.perf_counter()
        response = self.session.post(
            url,
            data=payload,
            headers=headers,
            timeout=self.timeout,
            allow_redirects=False,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000.0

        if not expect_block and response.status_code in (423, 429):
            raise KillSwitchTriggeredError(
                f"Aborted run {self.run_id}: unexpected HTTP {response.status_code} from {url}"
            )

        return LoginProbeResult(
            url=url,
            status_code=response.status_code,
            elapsed_ms=round(elapsed_ms, 2),
            body=response.text,
            body_length=len(response.content),
            headers=dict(response.headers),
            run_id=self.run_id,
        )