from typing import List
import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

class Settings:
    """Configuration settings for the ClAuDe API"""
    
    # API Keys
    perplexity_api_key: str = os.getenv("PERPLEXITY_API_KEY", "")
    
    # Server
    backend_host: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    backend_port: int = int(os.getenv("BACKEND_PORT", "8000"))
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000"]
    
    # Model settings
    model_name: str = "sonar"  # Perplexity's sonar model

settings = Settings()

