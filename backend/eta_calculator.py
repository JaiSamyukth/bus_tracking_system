import math
import logging
from typing import Optional, Tuple
from datetime import datetime, time
from geopy.distance import geodesic
from sqlalchemy.orm import Session
from models import RouteStop, Stop, GPSLog
from redis_client import redis_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ETACalculator:
    """
    Calculate Estimated Time of Arrival for buses at stops.
    Uses current location, speed, historical data, and traffic patterns.
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.default_speed_kmh = 25.0
        self.stop_dwell_time_sec = 60
        self.geofence_radius_m = 100
    
    def calculate_eta(
        self,
        bus_id: str,
        current_lat: float,
        current_lon: float,
        current_speed: float,
        stop_id: str,
        route_id: str
    ) -> Optional[dict]:
        """
        Calculate ETA for a bus to reach a specific stop.
        """
        try:
            cached_eta = redis_client.get_eta(stop_id, bus_id)
            if cached_eta:
                logger.debug(f"Using cached ETA for bus {bus_id} at stop {stop_id}")
                return cached_eta
            
            stop = self.db.query(Stop).filter(Stop.stop_id == stop_id).first()
            if not stop:
                logger.error(f"Stop {stop_id} not found")
                return None
            
            stop_location = self._parse_geometry(stop.location)
            if not stop_location:
                return None
            
            distance_km = self._calculate_distance(
                current_lat, current_lon,
                stop_location[0], stop_location[1]
            )
            
            avg_speed = self._get_average_speed(bus_id, route_id, current_speed)
            
            traffic_factor = self._get_traffic_factor()
            
            adjusted_speed = avg_speed * traffic_factor
            
            if adjusted_speed <= 0:
                adjusted_speed = self.default_speed_kmh
            
            travel_time_hours = distance_km / adjusted_speed
            travel_time_seconds = int(travel_time_hours * 3600)
            
            route_stop = self.db.query(RouteStop).filter(
                RouteStop.route_id == route_id,
                RouteStop.stop_id == stop_id
            ).first()
            
            remaining_stops = self._count_remaining_stops(
                bus_id, route_id, stop_id, current_lat, current_lon
            )
            
            dwell_time_total = remaining_stops * self.stop_dwell_time_sec
            
            total_eta_seconds = travel_time_seconds + dwell_time_total
            
            confidence = self._calculate_confidence(distance_km, avg_speed, current_speed)
            
            eta_data = {
                "stop_id": stop_id,
                "bus_id": bus_id,
                "eta_seconds": total_eta_seconds,
                "eta_minutes": int(total_eta_seconds / 60),
                "distance_km": round(distance_km, 2),
                "confidence": round(confidence, 2),
                "calculated_at": datetime.utcnow().isoformat(),
                "avg_speed": round(avg_speed, 1),
                "traffic_factor": round(traffic_factor, 2)
            }
            
            redis_client.set_eta(stop_id, bus_id, eta_data, ttl=15)
            
            return eta_data
            
        except Exception as e:
            logger.error(f"Error calculating ETA: {e}", exc_info=True)
            return None
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in kilometers."""
        try:
            distance = geodesic((lat1, lon1), (lat2, lon2)).kilometers
            return distance
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            return 0.0
    
    def _get_average_speed(self, bus_id: str, route_id: str, current_speed: float) -> float:
        """
        Get average speed from historical data.
        Falls back to current speed or default speed.
        """
        try:
            from datetime import timedelta
            
            recent_logs = self.db.query(GPSLog).filter(
                GPSLog.bus_id == bus_id,
                GPSLog.timestamp >= datetime.utcnow() - timedelta(minutes=10),
                GPSLog.speed > 0
            ).all()
            
            if recent_logs:
                avg_speed = sum(log.speed for log in recent_logs) / len(recent_logs)
                return avg_speed
            
            if current_speed > 0:
                return current_speed
            
            return self.default_speed_kmh
            
        except Exception as e:
            logger.error(f"Error getting average speed: {e}")
            return current_speed if current_speed > 0 else self.default_speed_kmh
    
    def _get_traffic_factor(self) -> float:
        """
        Get traffic adjustment factor based on time of day.
        Peak hours: 0.7 (slower), Off-peak: 1.0 (normal)
        """
        current_hour = datetime.now().hour
        
        if 8 <= current_hour <= 10 or 17 <= current_hour <= 20:
            return 0.7
        elif 12 <= current_hour <= 14:
            return 0.85
        else:
            return 1.0
    
    def _count_remaining_stops(
        self,
        bus_id: str,
        route_id: str,
        target_stop_id: str,
        current_lat: float,
        current_lon: float
    ) -> int:
        """Count number of stops between current location and target stop."""
        try:
            route_stops = self.db.query(RouteStop, Stop).join(Stop).filter(
                RouteStop.route_id == route_id
            ).order_by(RouteStop.stop_sequence).all()
            
            current_stop_seq = None
            target_stop_seq = None
            
            for rs, stop in route_stops:
                stop_location = self._parse_geometry(stop.location)
                if stop_location:
                    distance = self._calculate_distance(
                        current_lat, current_lon,
                        stop_location[0], stop_location[1]
                    )
                    
                    if distance <= 0.1 and current_stop_seq is None:
                        current_stop_seq = rs.stop_sequence
                
                if rs.stop_id == target_stop_id:
                    target_stop_seq = rs.stop_sequence
            
            if current_stop_seq and target_stop_seq:
                remaining = max(0, target_stop_seq - current_stop_seq - 1)
                return remaining
            
            return 2
            
        except Exception as e:
            logger.error(f"Error counting remaining stops: {e}")
            return 2
    
    def _calculate_confidence(self, distance_km: float, avg_speed: float, current_speed: float) -> float:
        """
        Calculate confidence level of ETA prediction (0.0 to 1.0).
        Higher confidence for shorter distances and consistent speeds.
        """
        try:
            distance_confidence = 1.0 if distance_km < 5 else 0.7 if distance_km < 10 else 0.5
            
            if avg_speed > 0 and current_speed > 0:
                speed_diff = abs(current_speed - avg_speed) / avg_speed
                speed_confidence = max(0.5, 1.0 - speed_diff)
            else:
                speed_confidence = 0.6
            
            overall_confidence = (distance_confidence + speed_confidence) / 2
            return max(0.3, min(1.0, overall_confidence))
            
        except Exception as e:
            logger.error(f"Error calculating confidence: {e}")
            return 0.5
    
    def _parse_geometry(self, geometry) -> Optional[Tuple[float, float]]:
        """Parse PostGIS geometry to (lat, lon) tuple."""
        try:
            from geoalchemy2.shape import to_shape
            point = to_shape(geometry)
            return (point.y, point.x)
        except Exception as e:
            logger.error(f"Error parsing geometry: {e}")
            return None
    
    def is_bus_at_stop(self, bus_lat: float, bus_lon: float, stop_id: str) -> bool:
        """Check if bus is within geofence of a stop."""
        try:
            stop = self.db.query(Stop).filter(Stop.stop_id == stop_id).first()
            if not stop:
                return False
            
            stop_location = self._parse_geometry(stop.location)
            if not stop_location:
                return False
            
            distance_m = geodesic(
                (bus_lat, bus_lon),
                stop_location
            ).meters
            
            return distance_m <= self.geofence_radius_m
            
        except Exception as e:
            logger.error(f"Error checking bus at stop: {e}")
            return False
