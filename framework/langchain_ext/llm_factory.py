from __future__ import annotations

from langchain_openai import ChatOpenAI

from framework.config.settings import TestSettings


def build_llm(settings: TestSettings) -> ChatOpenAI | None:
    if not settings.enable_llm_case_design or not settings.openai_api_key:
        return None

    kwargs = {
        "model": settings.llm_model_name,
        "api_key": settings.openai_api_key,
        "temperature": 0,
    }
    if settings.llm_base_url:
        kwargs["base_url"] = settings.llm_base_url

    return ChatOpenAI(**kwargs)
