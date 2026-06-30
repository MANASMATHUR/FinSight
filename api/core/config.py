from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    tinyfish_api_key: str = Field(default="mock_key_for_testing", description="TinyFish API Key")
    openai_api_key: str = Field(default="mock_key_for_testing", description="OpenAI API Key")
    timeout_seconds: int = Field(default=60, description="Default timeout for external APIs")
    max_concurrent_fetches: int = Field(default=3, description="Max concurrent URLs to fetch")
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
