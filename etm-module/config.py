import os
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

class ETMConfig(BaseModel):
    bus_id: str = os.getenv("BUS_ID", "")
    route_id: str = os.getenv("ROUTE_ID", "")
    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    api_key: str = os.getenv("API_KEY", "")
    gps_update_interval: int = int(os.getenv("GPS_UPDATE_INTERVAL", "10"))
    offline_queue_max_size: int = int(os.getenv("OFFLINE_QUEUE_MAX_SIZE", "1000"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    def validate_config(self):
        if not self.bus_id:
            raise ValueError("BUS_ID is required")
        if not self.api_key:
            raise ValueError("API_KEY is required")
        return True

config = ETMConfig()
