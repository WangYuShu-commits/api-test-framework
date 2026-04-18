from __future__ import annotations

from typing import Any

from requests import Response

from framework.models.api_models import ResponseExpectation


def assert_response(response: Response, expected: ResponseExpectation) -> None:
    assert response.status_code == expected.status_code, (
        f"Expected status {expected.status_code}, got {response.status_code}. "
        f"Body: {response.text}"
    )

    payload: dict[str, Any] | list[Any] | None
    try:
        payload = response.json()
    except ValueError:
        payload = None

    if expected.required_keys:
        assert isinstance(payload, dict), "Response JSON should be an object for key assertions."
        for key in expected.required_keys:
            assert key in payload, f"Missing required response key: {key}"

    for text in expected.contains_text:
        assert text in response.text, f"Expected text not found in response: {text}"
