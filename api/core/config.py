import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, computed_field

class Settings(BaseSettings):
    tinyfish_api_key: str = Field(default="", description="TinyFish API Key")
    openai_api_key: str = Field(default="", description="OpenAI API Key")
    frontend_url: str = Field(default="", description="Vercel frontend URL for CORS")
    cors_origins: str = Field(
        default="",
        description="Comma-separated CORS origins (overrides frontend_url if set)",
    )
    timeout_seconds: int = Field(default=60, description="Default timeout for external APIs")
    max_concurrent_fetches: int = Field(default=3, description="Max concurrent URLs to fetch")
    search_result_limit: int = Field(default=3, description="Max TinyFish search results to fetch")
    tinyfish_fetch_timeout_seconds: int = Field(default=150, description="TinyFish fetch timeout")
    llm_model: str = Field(default="gpt-4o", description="OpenAI model for synthesis")
    llm_max_tokens: int = Field(default=2000, description="Max tokens for LLM response")
    workflow_timeout_seconds: int = Field(default=120, description="Overall intelligence workflow timeout")
    use_search_snippets_only: bool = Field(
        default=False,
        description="Use TinyFish search snippets directly instead of full fetch",
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @computed_field
    @property
    def is_vercel(self) -> bool:
        return os.getenv("VERCEL") == "1"

    @computed_field
    @property
    def is_render(self) -> bool:
        return os.getenv("RENDER") == "true"

    @computed_field
    @property
    def runtime(self) -> str:
        if self.is_render:
            return "render"
        if self.is_vercel:
            return "vercel"
        return "local"

    @computed_field
    @property
    def is_configured(self) -> bool:
        placeholder = {"", "mock_key_for_testing", "your_tinyfish_key_here", "your_openai_key_here"}
        return (
            self.tinyfish_api_key not in placeholder
            and self.openai_api_key not in placeholder
        )

    @computed_field
    @property
    def allowed_origins(self) -> list[str]:
        if self.cors_origins.strip():
            return [origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()]
        if self.frontend_url.strip():
            return [self.frontend_url.strip().rstrip("/")]
        return ["*"]

    def model_post_init(self, __context) -> None:
        if self.is_render:
            self.workflow_timeout_seconds = max(self.workflow_timeout_seconds, 120)
            self.use_search_snippets_only = False
            self.search_result_limit = max(self.search_result_limit, 3)
            self.llm_model = os.getenv("FINSIGHT_LLM_MODEL", self.llm_model or "gpt-4o")
            return

        if not self.is_vercel:
            return

        self.search_result_limit = min(self.search_result_limit, 2)
        self.max_concurrent_fetches = min(self.max_concurrent_fetches, 2)
        self.tinyfish_fetch_timeout_seconds = min(self.tinyfish_fetch_timeout_seconds, 30)
        self.timeout_seconds = min(self.timeout_seconds, 30)
        self.llm_model = os.getenv("FINSIGHT_LLM_MODEL", "gpt-4o-mini")
        self.llm_max_tokens = min(self.llm_max_tokens, 900)
        self.workflow_timeout_seconds = min(self.workflow_timeout_seconds, 18)
        self.use_search_snippets_only = True

settings = Settings()
