from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DEBUG: bool = True

    DATABASE_URL: str
    GOTENBERG_URL: str = "http://localhost:3000"

    EMAIL_HOST: str
    EMAIL_USER: str
    EMAIL_PASSWORD: SecretStr
    EMAIL_PORT: int
    EMAIL_FROM: str
    KEYCLOAK_URL: str
    KEYCLOAK_REALM: str
    CORS_ORIGINS: str = ""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


# Pyright tutaj wariuje że nie ma żadnych argumentów, ale to nie jest błąd. Czytamy zmienne z pliku .env.
settings = Settings()  # pyright: ignore[reportCallIssue]
