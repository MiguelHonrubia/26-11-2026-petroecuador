from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

VALORES_VERDADEROS = {"1", "true", "yes", "on"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "nuevo-proyecto"
    debug: bool = False
    database_path: str = "productos.db"

    @field_validator("debug", mode="before")
    @classmethod
    def debug_tolerante(cls, valor):
        # Herramientas de Node.js usan DEBUG con otros valores (p. ej. "release"):
        # cualquier cosa que no sea un "sí" explícito cuenta como False.
        if isinstance(valor, str):
            return valor.strip().lower() in VALORES_VERDADEROS
        return valor


settings = Settings()
