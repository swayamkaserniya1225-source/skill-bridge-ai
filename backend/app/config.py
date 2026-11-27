from pathlib import Path

from pydantic_settings import BaseSettings

_BACKEND_DIR = Path(__file__).resolve().parents[1]
_DEFAULT_DB = f"sqlite:///{(_BACKEND_DIR / 'data' / 'skillbridge.db').as_posix()}"


class Settings(BaseSettings):
    DATABASE_URL: str = _DEFAULT_DB
    ADZUNA_APP_ID: str = ""
    ADZUNA_APP_KEY: str = ""
    DEFAULT_COUNTRY: str = "in"
    DAILY_API_CALL_BUDGET: int = 400
    LLM_PROVIDER: str = ""
    LLM_MODEL: str = ""
    LLM_API_KEY: str = ""
    MAX_UPLOAD_MB: int = 5
    CACHE_TTL_DAYS: int = 7
    # recommender weights (AGENTS.md 5.3)
    W_DEMAND: float = 0.4
    W_FIT: float = 0.2
    W_GAP_IMPACT: float = 0.3
    W_EFFORT: float = 0.1
    CORS_ORIGINS: str = "*"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
