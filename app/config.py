from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen3-vl"
    OLLAMA_VALIDATE_ON_INIT: bool = True
    OLLAMA_TEMPERATURE: float = 0.0
    # agrega lo que necesites (puerto, claves, etc.)

    class Config:
        env_file = ".env"

settings = Settings()
