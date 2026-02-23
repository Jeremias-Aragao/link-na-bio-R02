import os

def _normalize_db_url(url: str) -> str:
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg2://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url

class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class DefaultConfig(BaseConfig):
    DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(DATABASE_URL) if DATABASE_URL else "sqlite:///local.db"

class ProductionConfig(BaseConfig):
    DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(DATABASE_URL) if DATABASE_URL else "sqlite:///local.db"

config_by_name = {"default": DefaultConfig, "production": ProductionConfig}
