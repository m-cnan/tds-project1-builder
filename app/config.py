"""
Configurations for the application.

Reads environment variables and makes them available as constants.
Using Pydantic's BaseSettings for robust validation and type hints.
"""
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Predefined secret for endpoint verification
    APP_SECRET: str

    # GitHub credentials
    GITHUB_TOKEN: str
    GITHUB_USERNAME: str

    # AI Pipe token - can be set as AIPIPE_TOKEN or OPENAI_API_KEY
    AIPIPE_TOKEN: str = None
    OPENAI_API_KEY: str = None
    OPENAI_BASE_URL: str = "https://aipipe.org/openai/v1"

    class Config:
        env_file = ".env"
    
    @property
    def ai_token(self) -> str:
        """Return the AI token, preferring AIPIPE_TOKEN over OPENAI_API_KEY"""
        token = self.AIPIPE_TOKEN or self.OPENAI_API_KEY
        if not token:
            raise ValueError("Either AIPIPE_TOKEN or OPENAI_API_KEY must be set")
        return token

# Instantiate settings
settings = Settings()
