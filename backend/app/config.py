import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

# Point to the .env file in the project root (voice-llm/.env)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Base configuration shared across environments."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-fallback-secret-key")
    DEBUG = False
    TESTING = False
    PORT = int(os.getenv("PORT", 5000))
    APP_NAME = "VoiceReach AI"
    APP_VERSION = "1.0.0"

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/voicereach_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT configuration
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-fallback-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    # CORS & Security
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    RATELIMIT_ENABLED = True
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")

    # Document upload configuration (10 MB max, local storage)
    UPLOAD_FOLDER = str(BASE_DIR / "storage" / "documents")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024


class DevelopmentConfig(Config):
    """Local development configuration."""

    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"


class ProductionConfig(Config):
    """Production configuration with strict defaults."""

    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Isolated in-memory SQLite configuration for automated Pytest runs."""

    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
    RATELIMIT_ENABLED = False
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(env_name: str | None = None):
    """Return the config class matching FLASK_ENV (defaults to development)."""
    key = (env_name or os.getenv("FLASK_ENV", "development")).strip().lower()
    return CONFIG_MAP.get(key, DevelopmentConfig)
