from __future__ import annotations

from typing import Any

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field

from framework.models.api_models import ApiTestCase, LlmSuggestedChecks


class SuggestedCaseSchema(BaseModel):
    test_points: list[str] = Field(default_factory=list)
    risk_notes: list[str] = Field(default_factory=list)


class LangChainCaseDesigner:
    """
    默认只负责构造 prompt 和解析格式，便于你后续接入任意 LangChain ChatModel。
    如果没有配置真实 LLM，本类也可以安全返回空建议。
    """

    def __init__(self, llm: Any | None = None) -> None:
        self.llm = llm
        self.parser = JsonOutputParser(pydantic_object=SuggestedCaseSchema)
        self.prompt = PromptTemplate(
            template=(
                "You are a senior API test engineer.\n"
                "Based on the following API definition, suggest key test points and risks.\n"
                "{format_instructions}\n"
                "API case:\n"
                "{case_payload}\n"
            ),
            input_variables=["case_payload"],
            partial_variables={"format_instructions": self.parser.get_format_instructions()},
        )

    def suggest_checks(self, case: ApiTestCase) -> LlmSuggestedChecks:
        if self.llm is None:
            return LlmSuggestedChecks()

        chain = self.prompt | self.llm | self.parser
        result = chain.invoke({"case_payload": case.model_dump_json(indent=2)})
        parsed = SuggestedCaseSchema.model_validate(result)
        return LlmSuggestedChecks(
            test_points=parsed.test_points,
            risk_notes=parsed.risk_notes,
        )
