from __future__ import annotations

import json
from typing import Any

import allure
from requests import Response

from framework.models.api_models import ApiTestCase


def attach_case_meta(case: ApiTestCase) -> None:
    allure.dynamic.feature("OpenAPI Contract")
    if case.tags:
        allure.dynamic.story(", ".join(case.tags))
    allure.dynamic.title(f"[{case.method}] {case.title}")

    allure.attach(
        case.model_dump_json(indent=2),
        name="case_payload",
        attachment_type=allure.attachment_type.JSON,
    )


def attach_http_trace(case: ApiTestCase, response: Response) -> None:
    request_payload: dict[str, Any] = {
        "method": case.method,
        "path": case.path,
        "headers": case.headers,
        "query": case.query,
        "json_body": case.json_body,
    }
    allure.attach(
        json.dumps(request_payload, ensure_ascii=False, indent=2),
        name="request",
        attachment_type=allure.attachment_type.JSON,
    )

    response_body: str
    try:
        response_body = json.dumps(response.json(), ensure_ascii=False, indent=2)
    except ValueError:
        response_body = response.text

    allure.attach(
        response_body,
        name=f"response_{response.status_code}",
        attachment_type=allure.attachment_type.JSON,
    )
