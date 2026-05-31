"""Application configuration (environment-driven)."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Loads settings from environment and optional `.env` file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openrouter_api_key: str = Field(validation_alias="OPENROUTER_API_KEY")
    openrouter_base_url: str = Field(
        default="https://openrouter.ai/api/v1",
        validation_alias="OPENROUTER_BASE_URL",
    )
    openrouter_model: str = Field(
        default="openai/gpt-4o-mini",
        validation_alias="OPENROUTER_MODEL",
    )
    openrouter_max_tokens: int = Field(
        default=8192,
        validation_alias="OPENROUTER_MAX_TOKENS",
    )
    openrouter_http_referer: str = Field(default="", validation_alias="OPENROUTER_HTTP_REFERER")
    openrouter_app_name: str = Field(default="", validation_alias="OPENROUTER_APP_NAME")

    tavily_api_key: str | None = Field(default=None, validation_alias="TAVILY_API_KEY")

    langchain_api_key: str | None = Field(default=None, validation_alias="LANGCHAIN_API_KEY")
    langchain_tracing_v2: bool = Field(default=False, validation_alias="LANGCHAIN_TRACING_V2")

    google_credentials_path: str | None = Field(
        default=None,
        validation_alias="GOOGLE_CREDENTIALS_PATH",
    )
    google_document_id: str | None = Field(default=None, validation_alias="GOOGLE_DOCUMENT_ID")

    github_token: str | None = Field(default=None, validation_alias="GITHUB_TOKEN")

    export_dir: Path = Field(default=Path("./exports"), validation_alias="EXPORT_DIR")

    def apply_tracing_env(self) -> None:
        """Set process env for LangSmith when configured."""
        import os

        if self.langchain_api_key:
            os.environ["LANGCHAIN_API_KEY"] = self.langchain_api_key
        os.environ["LANGCHAIN_TRACING_V2"] = "true" if self.langchain_tracing_v2 else "false"
