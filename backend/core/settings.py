"""Application settings and configuration."""

from typing import Literal
from urllib.parse import quote_plus
from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Strands Agents Backend"
    app_version: str = "0.1.0"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = True

    # API
    api_v1_prefix: str = "/api/v1"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True

    mongodb_database: str = Field(
        default="strands_agents", validation_alias="MONGO_DATABASE"
    )
    mongo_initdb_root_username: str | None = Field(
        default=None, validation_alias="MONGO_INITDB_ROOT_USERNAME"
    )
    mongo_initdb_root_password: str | None = Field(
        default=None, validation_alias="MONGO_INITDB_ROOT_PASSWORD"
    )
    mongo_host: str = Field(default="localhost", validation_alias="MONGO_HOST")
    mongo_port: int = Field(default=27017, validation_alias="MONGO_PORT")

    @computed_field
    @property
    def mongodb_url(self) -> str:
        host = self.mongo_host
        port = self.mongo_port
        if self.mongo_initdb_root_username and self.mongo_initdb_root_password:
            user = quote_plus(self.mongo_initdb_root_username)
            pwd = quote_plus(self.mongo_initdb_root_password)
            return f"mongodb://{user}:{pwd}@{host}:{port}/?authSource=admin"
        return f"mongodb://{host}:{port}"

    # Gemini API
    litellm_master_key: str = Field(default="", validation_alias="LITELLM_MASTER_KEY")
    litellm_base_url: str = Field(default="", validation_alias="LITELLM_BASE_URL")


# Create a global settings instance
settings = Settings()
