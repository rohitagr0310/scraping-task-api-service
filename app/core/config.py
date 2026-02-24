import os

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Configs(BaseSettings):
    # base
    API_V1_STR: str = "/api/v1"

    # auth
    SECRET_KEY: str = os.getenv(key="SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv(key="ACCESS_TOKEN_EXPIRE_MINUTES", default=60)
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(
        os.getenv(key="REFRESH_TOKEN_EXPIRE_DAYS", default=7)
    )

    # database
    DATABASE_URI: str = os.getenv(key="DATABASE_URI")

    # celery
    CELERY_BROKER_URL: str = os.getenv(
        key="CELERY_BROKER_URL", default="redis://localhost:6379/0"
    )
    CELERY_RESULT_BACKEND: str = os.getenv(
        key="CELERY_RESULT_BACKEND", default="redis://localhost:6379/0"
    )

    # roles
    ADMIN_ROLE: str = "admin"
    USER_ROLE: str = "user"
