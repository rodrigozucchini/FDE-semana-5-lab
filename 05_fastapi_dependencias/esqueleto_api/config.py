# Configuración: lee el archivo .env (≈ @nestjs/config)
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")  # de dónde leer

    nombre_app: str = "API sin nombre"  # lee NOMBRE_APP del .env


config = Config()
