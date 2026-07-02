import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, computed_field

class Settings(BaseSettings):
    tinyfish_api_key: str = Field(default="", description="TinyFish API Key")
    openai_api_key: str = Field(default="", description="OpenAI API Key")
    timeout_seconds: int = Field(default=60, description="Default timeout for external APIs")
    max_concurrent_fetches: int = Field(default=3, description="Max concurrent URLs to fetch")
    search_result_limit: int = Field(default=3, description="Max TinyFish search results to fetch")
    tinyfish_fetch_timeout_seconds: int = Field(default=150, description="TinyFish fetch timeout")
    llm_model: str = Field(default="gpt-4o", description="OpenAI model for synthesis")
    llm_max_tokens: int = Field(default=2000, description="Max tokens for LLM response")
    workflow_timeout_seconds: int = Field(default=120, description="Overall intelligence workflow timeout")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @computed_field
    @property
    def is_vercel(self) -> bool:
        return os.getenv("VERCEL") == "1"

    @computed_field
    @property
    def is_configured(self) -> bool:
        placeholder = {"", "mock_key_for_testing", "your_tinyfish_key_here", "your_openai_key_here"}
        return (
            self.tinyfish_api_key not in placeholder
            and self.openai_api_key not in placeholder
        )

    def model_post_init(self, __context) -> None:
        if not self.is_vercel:
            return
        self.search_result_limit = min(self.search_result_limit, 2)
        self.max_concurrent_fetches = min(self.max_concurrent_fetches, 2)
        self.tinyfish_fetch_timeout_seconds = min(self.tinyfish_fetch_timeout_seconds, 30)
        self.timeout_seconds = min(self.timeout_seconds, 30)
        self.llm_model = os.getenv("FINSIGHT_LLM_MODEL", "gpt-4o-mini")
        self.llm_max_tokens = min(self.llm_max_tokens, 1500)
        self.workflow_timeout_seconds = min(self.workflow_timeout_seconds, 55)

settings = Settings()
