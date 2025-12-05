from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Configuration settings for the ClAuDe API"""
    
    # API Keys
    anthropic_api_key: str = ""
    
    # Server
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    environment: str = "development"
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000"]
    
    # Model settings
    model_name: str = "claude-3-5-sonnet-20241022"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
