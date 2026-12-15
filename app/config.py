from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    django_api_base_url: str = "http://127.0.0.1:8009"
    host: str = "0.0.0.0"
    port: int = 8010
    database_url: str = "sqlite+aiosqlite:///./data/ai_gateway.db"
    max_images: int = 6
    max_image_bytes: int = 10 * 1024 * 1024
    request_timeout_sec: float = 90.0

    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_storage_bucket_name: str = ""
    aws_s3_region_name: str = "ap-south-1"
    aws_s3_prefix: str = "ai-evidence/"


@lru_cache
def get_settings() -> Settings:
    return Settings()