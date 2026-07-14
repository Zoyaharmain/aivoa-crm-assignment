import os
from typing import List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings management using Pydantic Settings v2.
    Loads and validates environment variables from the root .env file.
    """
    # --- System Configurations ---
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    PROJECT_NAME: str = "AI-First CRM HCP Interaction System"
    API_V1_STR: str = "/api/v1"

    # --- Database Configurations ---
    # Expects a postgresql+asyncpg:// connection string
    DATABASE_URL: str

    # --- AI & LLM Configurations ---
    GROQ_API_KEY: str
    GROQ_MODEL_NAME: str = "gemma2-9b-it"

    # --- Networking & CORS ---
    # Parsed into a list of strings to support multiple environments cleanly
    ALLOWED_HOSTS: Union[str, List[str]] = ["http://localhost:3000"]

    @field_validator("ALLOWED_HOSTS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """
        Converts a comma-separated string of hosts from the .env file 
        into a clean, iterable list of strings for FastAPI CORS middleware.
        """
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(f"Invalid format for ALLOWED_HOSTS: {v}")

    # Configures Pydantic to look for the .env file one directory up from this app folder
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore" # Prevents startup failure if extra variables exist in the system environment
    )


# Instantiate a singleton to share the configuration state across the app modules cleanly
settings = Settings()