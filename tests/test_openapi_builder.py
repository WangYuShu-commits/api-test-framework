from framework.swagger.builder import OpenApiCaseBuilder
from framework.swagger.parser import OpenApiParser


def test_openapi_parser_loads_local_json():
    schema = OpenApiParser("examples/swagger/petstore_openapi.json").load()
    assert schema["openapi"] == "3.0.1"
    assert "/pet/findByStatus" in schema["paths"]


def test_case_builder_creates_cases_from_openapi():
    schema = OpenApiParser("examples/swagger/petstore_openapi.json").load()
    cases = OpenApiCaseBuilder(schema).build_cases()

    assert len(cases) == 1
    assert cases[0].case_id == "findPetsByStatus"
    assert cases[0].method == "GET"
    assert cases[0].query["status"] == "available"
    assert cases[0].expected.status_code == 200
