from ipaddress import ip_address
from urllib.parse import urlparse

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings. The service and model endpoint are loopback-only."""

    model_config = SettingsConfigDict(
        env_prefix="STATIC_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    host: str = "127.0.0.1"
    port: int = 8765
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:7b"
    request_timeout_seconds: float = 90.0
    data_dir: str | None = None

    @field_validator("ollama_url")
    @classmethod
    def require_loopback_ollama(cls, value: str) -> str:
        parsed = urlparse(value)
        host = parsed.hostname
        if parsed.scheme != "http" or not host:
            raise ValueError("Ollama must use a local HTTP endpoint.")
        try:
            is_loopback = ip_address(host).is_loopback
        except ValueError:
            is_loopback = host.casefold() == "localhost"
        if not is_loopback:
            raise ValueError("STATIC only supports a loopback Ollama endpoint.")
        return value.rstrip("/")


settings = Settings()
