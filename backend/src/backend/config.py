from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    database_url: str
    session_expire_minutes: int = 10080
    cookie_secure: bool = False
    password_reset_expire_minutes: int = 60
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_starttls: bool = False
    mail_from: str = "noreply@localhost"
    frontend_url: str = "http://localhost:5173"


settings = Settings()  # pyright: ignore[reportCallIssue]
