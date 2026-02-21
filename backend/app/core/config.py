"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # AWS Bedrock
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_session_token: str = ""
    aws_default_region: str = "us-west-2"
    bedrock_model_id: str = "us.anthropic.claude-3-5-haiku-20241022-v1:0"

    # Neo4j
    neo4j_uri: str = "neo4j+s://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = ""

    # MiniMax TTS
    minimax_api_key: str = ""
    minimax_group_id: str = ""

    # Datadog
    dd_api_key: str = ""
    dd_site: str = "datadoghq.com"

    # YouTube (optional)
    youtube_api_key: str = ""

    # App
    app_env: str = "development"
    audio_storage_path: str = "./static/audio"

    @property
    def audio_dir(self) -> Path:
        """Resolve audio storage path and ensure it exists."""
        p = Path(self.audio_storage_path)
        p.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings singleton."""
    return Settings()