from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import allure
import pytest

from framework.client.http_client import ApiClient
from framework.config.settings import TestSettings, get_settings
from framework.enterprise.hooks import TokenProvider
from framework.runner import load_test_cases


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--base-url", action="store", default=None, help="Override API base url.")
    parser.addoption(
        "--openapi-source",
        action="store",
        default=None,
        help="Override OpenAPI/Swagger file path.",
    )
    parser.addoption(
        "--enterprise-hooks",
        action="store_true",
        default=None,
        dest="enterprise_hooks",
        help="Enable enterprise auth/header/business-rule hooks.",
    )
    parser.addoption(
        "--no-enterprise-hooks",
        action="store_false",
        default=None,
        dest="enterprise_hooks",
        help="Disable enterprise auth/header/business-rule hooks.",
    )


@pytest.fixture(scope="session")
def settings(pytestconfig: pytest.Config) -> TestSettings:
    current = get_settings().model_copy(deep=True)
    base_url = pytestconfig.getoption("--base-url")
    openapi_source = pytestconfig.getoption("--openapi-source")
    enterprise_hooks = pytestconfig.getoption("enterprise_hooks")

    if base_url:
        current.base_url = base_url
    if openapi_source:
        current.openapi_source = openapi_source
    if enterprise_hooks is not None:
        current.enable_enterprise_hooks = enterprise_hooks
    return current


def pytest_configure(config: pytest.Config) -> None:
    alluredir = config.getoption("--alluredir", default=None)
    if not alluredir:
        return

    output = Path(alluredir)
    output.mkdir(parents=True, exist_ok=True)

    current = get_settings()
    env_content = "\n".join(
        [
            f"BASE_URL={current.base_url}",
            f"OPENAPI_SOURCE={current.openapi_source}",
            f"REQUEST_TIMEOUT={current.request_timeout}",
            f"ENABLE_LLM_CASE_DESIGN={current.enable_llm_case_design}",
            f"ENABLE_ENTERPRISE_HOOKS={current.enable_enterprise_hooks}",
            f"LLM_MODEL_NAME={current.llm_model_name}",
            f"GENERATED_AT_UTC={datetime.now(timezone.utc).isoformat()}",
        ]
    )
    (output / "environment.properties").write_text(env_content, encoding="utf-8")
    categories = [
        {
            "name": "Assertion Failure",
            "matchedStatuses": ["failed"],
            "messageRegex": ".*AssertionError.*|.*Expected status.*|.*Missing required response key.*",
        },
        {
            "name": "Request Timeout",
            "matchedStatuses": ["broken", "failed"],
            "messageRegex": ".*Timeout.*|.*ReadTimeout.*|.*ConnectTimeout.*",
        },
        {
            "name": "Connection Error",
            "matchedStatuses": ["broken", "failed"],
            "messageRegex": ".*ConnectionError.*|.*Max retries exceeded.*|.*Failed to establish a new connection.*",
        },
        {
            "name": "HTTP 5xx Response",
            "matchedStatuses": ["failed"],
            "messageRegex": ".*got 5\\d\\d.*|.*response_5\\d\\d.*",
        },
        {
            "name": "Schema Or Data Issue",
            "matchedStatuses": ["broken", "failed"],
            "messageRegex": ".*ValidationError.*|.*JSONDecodeError.*|.*KeyError.*|.*TypeError.*",
        },
    ]
    (output / "categories.json").write_text(
        json.dumps(categories, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    allure.attach(
        f"{report.duration:.4f}s",
        name="execution_duration",
        attachment_type=allure.attachment_type.TEXT,
    )

    if report.failed:
        longrepr_text = report.longreprtext if hasattr(report, "longreprtext") else str(report.longrepr)
        allure.attach(
            longrepr_text,
            name="failure_traceback",
            attachment_type=allure.attachment_type.TEXT,
        )


@pytest.fixture(scope="session")
def api_client(settings: TestSettings) -> ApiClient:
    return ApiClient(base_url=settings.base_url, timeout=settings.request_timeout)


@pytest.fixture(scope="session")
def contract_cases(settings: TestSettings):
    return load_test_cases(settings)


@pytest.fixture(scope="session")
def enterprise_hooks_enabled(settings: TestSettings) -> bool:
    return settings.enable_enterprise_hooks


@pytest.fixture(scope="session")
def token_provider() -> TokenProvider:
    return TokenProvider()
