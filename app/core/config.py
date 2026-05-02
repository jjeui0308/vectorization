from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["local", "development", "production"]


class Settings(BaseSettings):
    app_name: str = Field("Core API", validation_alias="APP_NAME")
    app_env: Environment = Field("local", validation_alias="APP_ENV")
    port: int = Field(9000, validation_alias="PORT")

    model_config = SettingsConfigDict(extra="ignore", )


@lru_cache
def get_settings() -> Settings:
    return Settings()
