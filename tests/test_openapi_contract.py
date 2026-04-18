from __future__ import annotations

import pytest

from framework.assertions.response_assert import assert_response
from framework.client.http_client import ApiClient
from framework.config.settings import get_settings
from framework.enterprise.hooks import TokenProvider, add_enterprise_headers, assert_business_rules
from framework.reporting.allure_helper import attach_case_meta, attach_http_trace
from framework.runner import load_test_cases


def _contract_cases():
    settings = get_settings()
    return load_test_cases(settings)


@pytest.mark.contract
@pytest.mark.parametrize("case", _contract_cases(), ids=lambda c: c.case_id)
def test_openapi_contract(
    case,
    api_client: ApiClient,
    enterprise_hooks_enabled: bool,
    token_provider: TokenProvider,
):
    attach_case_meta(case)
    request_headers = case.headers
    if enterprise_hooks_enabled:
        token = token_provider.get_token()
        request_headers = add_enterprise_headers(case, token)

    response = api_client.send(
        method=case.method,
        path=case.path,
        headers=request_headers,
        params=case.query,
        json_body=case.json_body,
    )
    traced_case = case.model_copy(update={"headers": request_headers})
    attach_http_trace(traced_case, response)
    assert_response(response, case.expected)
    if enterprise_hooks_enabled:
        try:
            payload = response.json()
        except ValueError:
            payload = response.text
        assert_business_rules(case, payload)
