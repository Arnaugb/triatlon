
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    user: str = Field(validation_alias="POSTGRES_USER")
    password: str = Field(validation_alias="POSTGRES_PASSWORD")
    db: str = Field(validation_alias="POSTGRES_DB")
    db_url : str = Field(validation_alias="DATABASE_URL")
    cors_origins: list[str] = ["http://localhost:3000","http://localhost:5173"]
    jwt_secret_key: str = Field(validation_alias="jwt_secret_key")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings() # type: ignore[call-arg]

