"""
Configuration settings for AI Infrastructure Monitoring System
"""

from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "AI Infrastructure Monitoring System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql://infra_user:infra_pass@localhost:5432/infrastructure_monitoring"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Security
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "https://infra.telangana.gov.in",
        "https://ghmc.gov.in"
    ]

    # ML Models
    POTHOLE_MODEL_PATH: str = "ml_models/pothole_yolov8.pt"
    CONSTRUCTION_MODEL_PATH: str = "ml_models/construction_unet.pth"
    CONFIDENCE_THRESHOLD: float = 0.6

    # Storage
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB

    # GenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = "gpt-4"
    EMBEDDING_MODEL: str = "text-embedding-ada-002"

    # Geospatial
    DEFAULT_CITY: str = "Hyderabad"
    DEFAULT_STATE: str = "Telangana"
    MAP_CENTER_LAT: float = 17.385044
    MAP_CENTER_LON: float = 78.486671

    # Video Processing
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    VIDEO_FRAME_RATE: int = 5  # frames per second to process

    # Notifications
    SMS_API_KEY: str = os.getenv("SMS_API_KEY", "")
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 587
    EMAIL_USER: str = os.getenv("EMAIL_USER", "")
    EMAIL_PASSWORD: str = os.getenv("EMAIL_PASSWORD", "")

    # WhatsApp Integration
    WHATSAPP_API_KEY: str = os.getenv("WHATSAPP_API_KEY", "")
    WHATSAPP_PHONE_NUMBER_ID: str = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
