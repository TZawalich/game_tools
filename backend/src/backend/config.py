from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    database_url: str
    session_expire_minutes: int = 10080
    cookie_secure: bool = False


settings = Settings()  # pyright: ignore[reportCallIssue]
