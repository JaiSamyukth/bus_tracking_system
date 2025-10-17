import json
import logging
from datetime import datetime
from typing import Optional, Dict
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GPSCollector:
    def __init__(self, use_mock_data: bool = False):
        self.use_mock_data = use_mock_data
        self.gpsd_client = None
        
        if not use_mock_data:
            try:
                import gpsd
                gpsd.connect()
                self.gpsd_client = gpsd
                logger.info("Connected to GPSD")
            except Exception as e:
                logger.warning(f"Failed to connect to GPSD: {e}. Falling back to mock data.")
                self.use_mock_data = True
    
    def get_gps_data(self) -> Optional[Dict]:
        """
        Collect GPS data from the device.
        Returns dict with latitude, longitude, speed, heading, accuracy.
        """
        try:
            if self.use_mock_data:
                return self._get_mock_data()
            
            packet = self.gpsd_client.get_current()
            
            if packet.mode < 2:
                logger.warning("No GPS fix available")
                return None
            
            gps_data = {
                "latitude": packet.lat,
                "longitude": packet.lon,
                "speed": packet.speed() * 3.6 if hasattr(packet, 'speed') else 0.0,  # Convert m/s to km/h
                "heading": packet.track if hasattr(packet, 'track') else 0.0,
                "accuracy": packet.error.get('epx', 10.0) if hasattr(packet, 'error') else 10.0,
                "altitude": packet.alt if hasattr(packet, 'alt') else 0.0,
                "satellites": packet.sats if hasattr(packet, 'sats') else 0
            }
            
            logger.debug(f"GPS Data: {gps_data}")
            return gps_data
            
        except Exception as e:
            logger.error(f"Error collecting GPS data: {e}")
            return None
    
    def _get_mock_data(self) -> Dict:
        """
        Generate mock GPS data for testing.
        Simulates movement along a route.
        """
        import random
        base_lat = 12.9716
        base_lon = 77.5946
        
        offset_lat = random.uniform(-0.01, 0.01)
        offset_lon = random.uniform(-0.01, 0.01)
        
        return {
            "latitude": base_lat + offset_lat,
            "longitude": base_lon + offset_lon,
            "speed": random.uniform(20.0, 50.0),
            "heading": random.uniform(0.0, 360.0),
            "accuracy": random.uniform(3.0, 10.0),
            "altitude": random.uniform(800.0, 900.0),
            "satellites": random.randint(4, 12)
        }
    
    def is_valid_location(self, gps_data: Dict) -> bool:
        """Validate GPS coordinates."""
        if not gps_data:
            return False
        
        lat = gps_data.get("latitude", 0)
        lon = gps_data.get("longitude", 0)
        
        # Basic validation: India boundaries (approx)
        if not (6.0 <= lat <= 37.0 and 68.0 <= lon <= 97.5):
            logger.warning(f"GPS coordinates outside India: {lat}, {lon}")
            return False
        
        # Accuracy check
        if gps_data.get("accuracy", 100) > 50:
            logger.warning(f"GPS accuracy too low: {gps_data.get('accuracy')}")
            return False
        
        return True
