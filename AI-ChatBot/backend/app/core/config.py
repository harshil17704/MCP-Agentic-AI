from dotenv import load_dotenv
import os
from typing import List

load_dotenv()

class Settings:
    """
    Application configuration settings.

    This class defines all core configuration values used throughout the
    application, including database configuration, JWT settings, and
    public (unauthenticated) route prefixes.

    Attributes:
    """

    APP_NAME : str = os.getenv("APP_NAME")
    DEBUG : bool = os.getenv("DEBUG") == "True"

    # Databse Congiguration

    DB_TYPE : str = os.getenv("DB_TYPE")
    DATABASE_URL : str = os.getenv("DATABASE_URL")

    JWT_SECRET_KEY : str = os.getenv("SECRET_KEY")
    JWT_ALGORITHM : str = os.getenv("ALGORITHM")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES : int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

    PUBLIC_PATH: List[str] = ["/login", "/register", "/auth/login", "/auth/register", "/docs", "/openapi.json"]


settings = Settings()
