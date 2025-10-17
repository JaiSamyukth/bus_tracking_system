import redis
import json
import logging
from typing import Optional, Dict, List
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self):
        self.redis = redis.from_url(settings.redis_url, decode_responses=True)
        self.test_connection()
    
    def test_connection(self):
        try:
            self.redis.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            raise
    
    def set_bus_location(self, bus_id: str, location_data: Dict, ttl: int = 60):
        """Cache current bus location."""
        key = f"bus:location:{bus_id}"
        try:
            self.redis.setex(key, ttl, json.dumps(location_data))
        except Exception as e:
            logger.error(f"Error caching bus location: {e}")
    
    def get_bus_location(self, bus_id: str) -> Optional[Dict]:
        """Retrieve cached bus location."""
        key = f"bus:location:{bus_id}"
        try:
            data = self.redis.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Error retrieving bus location: {e}")
            return None
    
    def set_route_buses(self, route_id: str, bus_ids: List[str], ttl: int = 30):
        """Cache active buses on a route."""
        key = f"route:buses:{route_id}"
        try:
            self.redis.setex(key, ttl, json.dumps(bus_ids))
        except Exception as e:
            logger.error(f"Error caching route buses: {e}")
    
    def get_route_buses(self, route_id: str) -> Optional[List[str]]:
        """Retrieve active buses on a route."""
        key = f"route:buses:{route_id}"
        try:
            data = self.redis.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Error retrieving route buses: {e}")
            return None
    
    def set_eta(self, stop_id: str, bus_id: str, eta_data: Dict, ttl: int = 15):
        """Cache ETA calculation."""
        key = f"eta:{stop_id}:{bus_id}"
        try:
            self.redis.setex(key, ttl, json.dumps(eta_data))
        except Exception as e:
            logger.error(f"Error caching ETA: {e}")
    
    def get_eta(self, stop_id: str, bus_id: str) -> Optional[Dict]:
        """Retrieve cached ETA."""
        key = f"eta:{stop_id}:{bus_id}"
        try:
            data = self.redis.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Error retrieving ETA: {e}")
            return None
    
    def set_trip_status(self, trip_id: str, trip_data: Dict, ttl: int = 3600):
        """Cache trip status."""
        key = f"trip:status:{trip_id}"
        try:
            self.redis.setex(key, ttl, json.dumps(trip_data))
        except Exception as e:
            logger.error(f"Error caching trip status: {e}")
    
    def get_trip_status(self, trip_id: str) -> Optional[Dict]:
        """Retrieve trip status."""
        key = f"trip:status:{trip_id}"
        try:
            data = self.redis.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Error retrieving trip status: {e}")
            return None
    
    def increment_rate_limit(self, identifier: str, window: int = 60) -> int:
        """Rate limiting counter."""
        key = f"ratelimit:{identifier}"
        try:
            pipe = self.redis.pipeline()
            pipe.incr(key)
            pipe.expire(key, window)
            result = pipe.execute()
            return result[0]
        except Exception as e:
            logger.error(f"Error in rate limiting: {e}")
            return 0
    
    def check_rate_limit(self, identifier: str, max_requests: int = 60) -> bool:
        """Check if rate limit exceeded."""
        count = self.increment_rate_limit(identifier)
        return count <= max_requests

redis_client = RedisClient()
