from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Authentication
    BETTER_AUTH_SECRET: str

    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/todo_db"

    # Environment
    ENVIRONMENT: str = "development"

    # JWT Configuration
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 24

    # OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o"

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
