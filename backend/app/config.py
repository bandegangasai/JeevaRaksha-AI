"""
Backend Application Configuration & Settings.
"""

from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
import json


class Settings(BaseSettings):
    APP_NAME: str = "JeevaRaksha AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"
    
    # Security & Auth
    SECRET_KEY: str = "jeevaraksha-super-secret-jwt-key-2026-secure-random-token"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Database
    DATABASE_URL: str = "sqlite:///./jeevaraksha.db"
    
    # AI Detection Thresholds
    CONFIDENCE_THRESHOLD_LOW: float = 0.40
    CONFIDENCE_THRESHOLD_MEDIUM: float = 0.65
    CONFIDENCE_THRESHOLD_HIGH: float = 0.85
    TEMPORAL_VERIFICATION_FRAMES: int = 6
    MAX_VIDEO_UPLOAD_MB: int = 100
    EVIDENCE_RETENTION_DAYS: int = 30
    
    # Emergency Notification Simulation
    SIMULATE_NOTIFICATIONS: bool = True
    EMERGENCY_DISPATCH_WEBHOOK: str = "https://api.emergency-services.local/v1/dispatch"
    
    # CORS
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "*",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, str) and v.startswith("["):
            return json.loads(v)
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
