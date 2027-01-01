import os

from authx import AuthXConfig, AuthX
from fastapi import security
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_PORT: int
    SECRET_KEY: str
    origins: list[str] = [
        "http://localhost:5174",
        "http://127.0.0.1:5174"
    ]

    @property
    def get_db(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def get_config(self):
        return AuthXConfig(
            JWT_SECRET_KEY=self.SECRET_KEY,
            JWT_ALGORITHM="HS256",
            JWT_TOKEN_LOCATION=["headers"]
        )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
security = AuthX(config=settings.get_config)