from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class TestSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    base_url: str = Field(default="https://petstore3.swagger.io/api/v3", alias="BASE_URL")
    openapi_source: str = Field(
        default="examples/swagger/petstore_openapi.json", alias="OPENAPI_SOURCE"
    )
    request_timeout: int = Field(default=20, alias="REQUEST_TIMEOUT")
    enable_llm_case_design: bool = Field(default=False, alias="ENABLE_LLM_CASE_DESIGN")
    enable_enterprise_hooks: bool = Field(default=False, alias="ENABLE_ENTERPRISE_HOOKS")
    llm_model_name: str = Field(default="gpt-4o-mini", alias="LLM_MODEL_NAME")
    llm_base_url: str | None = Field(default=None, alias="LLM_BASE_URL")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")


@lru_cache(maxsize=1)
def get_settings() -> TestSettings:
    return TestSettings()
