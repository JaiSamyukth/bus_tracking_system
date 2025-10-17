import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    database_url: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/bus_tracking")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-key")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    api_key_etm: str = os.getenv("API_KEY_ETM", "etm-api-key")
    cors_origins: list = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    gps_log_batch_size: int = 100
    gps_log_batch_interval: int = 30
    eta_cache_ttl: int = 15
    location_cache_ttl: int = 60
    
    class Config:
        env_file = ".env"

settings = Settings()
