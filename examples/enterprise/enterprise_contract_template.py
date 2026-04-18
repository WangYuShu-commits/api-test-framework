from __future__ import annotations

from dataclasses import dataclass
from time import time
from typing import Any

import pytest

from framework.assertions.response_assert import assert_response
from framework.client.http_client import ApiClient
from framework.models.api_models import ApiTestCase, ResponseExpectation


@dataclass
class TokenState:
    access_token: str = ""
    expire_at_epoch: float = 0.0


class TokenProvider:
    """
    Enterprise token template:
    - Keep token in memory for the test session.
    - Refresh when near expiry.
    - Replace `_fetch_new_token()` with your real auth API call.
    """

    def __init__(self) -> None:
        self.state = TokenState()

    def get_token(self) -> str:
        now = time()
        if not self.state.access_token or now >= self.state.expire_at_epoch - 30:
            token, expires_in = self._fetch_new_token()
            self.state.access_token = token
            self.state.expire_at_epoch = now + expires_in
        return self.state.access_token

    def _fetch_new_token(self) -> tuple[str, int]:
        # TODO: replace with your login/auth endpoint call.
        # return ("real_token", 3600)
        return ("demo-token", 3600)


def add_enterprise_headers(case: ApiTestCase, token: str) -> dict[str, str]:
    headers = dict(case.headers)
    headers.setdefault("Authorization", f"Bearer {token}")
    headers.setdefault("X-Tenant-Id", "demo-tenant")
    headers.setdefault("X-Trace-Id", case.case_id)
    return headers


def assert_business_rules(case: ApiTestCase, payload: Any) -> None:
    """
    Add your domain assertions here.
    Keep generic contract assertions in `assert_response`,
    and put business-specific checks in this function.
    """
    if case.path.startswith("/orders") and isinstance(payload, dict):
        # Example rule: order APIs must return a request id for traceability.
        assert "requestId" in payload, "Missing requestId in orders response."


@pytest.fixture(scope="session")
def token_provider() -> TokenProvider:
    return TokenProvider()


def execute_case_with_enterprise_hooks(
    case: ApiTestCase,
    api_client: ApiClient,
    token_provider: TokenProvider,
) -> None:
    token = token_provider.get_token()
    headers = add_enterprise_headers(case, token)

    response = api_client.send(
        method=case.method,
        path=case.path,
        headers=headers,
        params=case.query,
        json_body=case.json_body,
    )

    assert_response(response, case.expected)

    try:
        payload = response.json()
    except ValueError:
        payload = response.text
    assert_business_rules(case, payload)


if __name__ == "__main__":
    sample_case = ApiTestCase(
        case_id="demo_case",
        title="Demo Enterprise Case",
        method="GET",
        path="/health",
        expected=ResponseExpectation(status_code=200),
    )
    print("Template ready:", sample_case.case_id)
