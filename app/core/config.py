import os

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Configs(BaseSettings):
    # base
    API: str = "/api"
    V1_STR: str = "/v1"

    # auth
    SECRET_KEY: str = os.getenv(key="SECRET_KEY")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv(key="ACCESS_TOKEN_EXPIRE_MINUTES", default=60)
    )

    # database
    DATABASE_URI: str = os.getenv(key="DATABASE_URI")
