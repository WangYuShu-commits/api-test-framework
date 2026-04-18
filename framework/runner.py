from __future__ import annotations

from framework.config.settings import TestSettings
from framework.langchain_ext.llm_factory import build_llm
from framework.langchain_ext.test_designer import LangChainCaseDesigner
from framework.models.api_models import ApiTestCase
from framework.swagger.builder import OpenApiCaseBuilder
from framework.swagger.parser import OpenApiParser


def load_test_cases(settings: TestSettings) -> list[ApiTestCase]:
    schema = OpenApiParser(settings.openapi_source).load()
    cases = OpenApiCaseBuilder(schema).build_cases()
    designer = LangChainCaseDesigner(llm=build_llm(settings))

    # 这里不直接改变断言逻辑，而是把 AI 生成能力作为可扩展设计入口。
    for case in cases:
        designer.suggest_checks(case)

    return cases
