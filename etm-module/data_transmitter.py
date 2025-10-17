import requests
import json
import logging
import time
from datetime import datetime
from typing import Dict, Optional
from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataTransmitter:
    def __init__(self):
        self.api_url = f"{config.api_base_url}/api/v1/etm/location"
        self.headers = {
            "Content-Type": "application/json",
            "X-API-Key": config.api_key
        }
        self.session = requests.Session()
        self.max_retries = 3
        self.retry_delay = 5
    
    def send_location_data(self, gps_data: Dict, trip_id: Optional[str] = None) -> bool:
        """
        Send GPS location data to backend server.
        Returns True if successful, False otherwise.
        """
        try:
            payload = {
                "bus_id": config.bus_id,
                "route_id": config.route_id,
                "trip_id": trip_id,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "location": {
                    "latitude": gps_data["latitude"],
                    "longitude": gps_data["longitude"],
                    "accuracy": gps_data.get("accuracy", 10.0)
                },
                "speed": gps_data.get("speed", 0.0),
                "heading": gps_data.get("heading", 0.0),
                "altitude": gps_data.get("altitude", 0.0),
                "satellites": gps_data.get("satellites", 0)
            }
            
            response = self.session.post(
                self.api_url,
                json=payload,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"Location data sent successfully: {payload['location']}")
                return True
            else:
                logger.error(f"Failed to send data. Status: {response.status_code}, Response: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            logger.error("Connection error. Server might be unavailable.")
            return False
        except requests.exceptions.Timeout:
            logger.error("Request timeout")
            return False
        except Exception as e:
            logger.error(f"Error sending location data: {e}")
            return False
    
    def send_with_retry(self, gps_data: Dict, trip_id: Optional[str] = None) -> bool:
        """
        Send data with automatic retry on failure.
        """
        for attempt in range(self.max_retries):
            if self.send_location_data(gps_data, trip_id):
                return True
            
            if attempt < self.max_retries - 1:
                wait_time = self.retry_delay * (2 ** attempt)
                logger.info(f"Retry attempt {attempt + 1} in {wait_time} seconds...")
                time.sleep(wait_time)
        
        logger.error(f"Failed to send data after {self.max_retries} attempts")
        return False
    
    def fetch_configuration(self) -> Optional[Dict]:
        """
        Fetch latest configuration from server.
        """
        try:
            config_url = f"{config.api_base_url}/api/v1/etm/config/{config.bus_id}"
            response = self.session.get(
                config_url,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("Configuration fetched successfully")
                return response.json()
            else:
                logger.warning(f"Failed to fetch config. Status: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching configuration: {e}")
            return None
