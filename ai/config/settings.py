# config/settings.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Definišemo SVA polja koja želiš da čitaš iz .env
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_TEMPERATURE: float = 0.7
    ENV: str = "dev"

    # Pydantic v2 stil konfiguracije
    model_config = SettingsConfigDict(
        env_file=".env",           # čitaj promenljive iz .env
        env_file_encoding="utf-8",
        case_sensitive=False,      # dozvoli OPENAI_API_KEY / openai_api_key
        extra="ignore",            # ignoriši sve varijable koje nisu definisane kao polja
    )

settings = Settings()
