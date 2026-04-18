from __future__ import annotations

from typing import Any

from framework.models.api_models import ApiTestCase, ResponseExpectation


class OpenApiCaseBuilder:
    def __init__(self, schema: dict[str, Any]) -> None:
        self.schema = schema

    def build_cases(self) -> list[ApiTestCase]:
        paths = self.schema.get("paths", {})
        cases: list[ApiTestCase] = []

        for raw_path, methods in paths.items():
            for method, operation in methods.items():
                if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                    continue

                response_code = self._pick_expected_status(operation.get("responses", {}))
                case = ApiTestCase(
                    case_id=operation.get("operationId", f"{method}_{raw_path}".replace("/", "_")),
                    title=operation.get("summary", f"{method.upper()} {raw_path}"),
                    method=method.upper(),
                    path=raw_path,
                    tags=operation.get("tags", []),
                    query=self._build_default_query(operation.get("parameters", [])),
                    json_body=self._build_default_body(operation.get("requestBody")),
                    expected=ResponseExpectation(status_code=response_code),
                )
                cases.append(case)

        return cases

    @staticmethod
    def _pick_expected_status(responses: dict[str, Any]) -> int:
        for code in responses:
            if str(code).isdigit():
                return int(code)
        return 200

    @staticmethod
    def _build_default_query(parameters: list[dict[str, Any]]) -> dict[str, Any]:
        query: dict[str, Any] = {}
        for parameter in parameters:
            if parameter.get("in") != "query":
                continue
            name = parameter.get("name", "unknown")
            schema = parameter.get("schema", {})
            query[name] = OpenApiCaseBuilder._mock_value(schema)
        return query

    @staticmethod
    def _build_default_body(request_body: dict[str, Any] | None) -> dict[str, Any] | None:
        if not request_body:
            return None

        content = request_body.get("content", {})
        json_schema = content.get("application/json", {}).get("schema", {})
        if json_schema.get("type") == "object":
            result = {}
            for prop_name, prop_schema in json_schema.get("properties", {}).items():
                result[prop_name] = OpenApiCaseBuilder._mock_value(prop_schema)
            return result
        return None

    @staticmethod
    def _mock_value(schema: dict[str, Any]) -> Any:
        schema_type = schema.get("type", "string")
        if "default" in schema:
            return schema["default"]
        if "enum" in schema and schema["enum"]:
            return schema["enum"][0]
        if schema_type == "integer":
            return 1
        if schema_type == "number":
            return 1.0
        if schema_type == "boolean":
            return True
        if schema_type == "array":
            item_schema = schema.get("items", {"type": "string"})
            return [OpenApiCaseBuilder._mock_value(item_schema)]
        if schema_type == "object":
            return {}
        return "demo"
