from __future__ import annotations

from dataclasses import dataclass
from time import time
from typing import Any

from framework.models.api_models import ApiTestCase


@dataclass
class TokenState:
    access_token: str = ""
    expire_at_epoch: float = 0.0


class TokenProvider:
    """
    Enterprise token lifecycle helper.
    Replace `_fetch_new_token()` with your real auth implementation.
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
    if case.path.startswith("/orders") and isinstance(payload, dict):
        assert "requestId" in payload, "Missing requestId in orders response."
