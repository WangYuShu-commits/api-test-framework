from typing import Any

from pydantic import BaseModel, Field


class ResponseExpectation(BaseModel):
    status_code: int
    required_keys: list[str] = Field(default_factory=list)
    contains_text: list[str] = Field(default_factory=list)


class ApiTestCase(BaseModel):
    case_id: str
    title: str
    method: str
    path: str
    tags: list[str] = Field(default_factory=list)
    headers: dict[str, str] = Field(default_factory=dict)
    query: dict[str, Any] = Field(default_factory=dict)
    json_body: dict[str, Any] | list[Any] | None = None
    expected: ResponseExpectation


class LlmSuggestedChecks(BaseModel):
    test_points: list[str] = Field(default_factory=list)
    risk_notes: list[str] = Field(default_factory=list)
