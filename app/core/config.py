from pydantic import PostgresDsn, RedisDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    SQLALCHEMY_DATABASE_URL: PostgresDsn

    REDIS_DATABASE_URL: RedisDsn

    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ISS: str = "S. H. Huang"

    @computed_field
    @property
    def ASYNC_DATABASE_URL(self) -> str:
        return str(self.SQLALCHEMY_DATABASE_URL).replace(
            "postgresql://", "postgresql+asyncpg://"
        )


settings = Settings()
