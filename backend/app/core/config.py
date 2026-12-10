from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config : str = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg://app:app@localhost:5433/app"
    redis_url: str = "redis://localhost:6379/0"
    redis_backend_url: str = "redis://localhost:6379/1"
    
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_starttls: bool = False
    email_from: str = "noreply@example.com"

    webhook_url: str | None = None
    webhook_kind: Literal["slack", "teams"] = "slack"
    
settings = Settings()