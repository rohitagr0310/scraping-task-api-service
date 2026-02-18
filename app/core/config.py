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

    # roles
    ADMIN_ROLE: str = "admin"
    USER_ROLE: str = "user"
