from sqlalchemy import Column, String, Integer, Float, DateTime, Date, Time, ForeignKey, Boolean, Text, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from geoalchemy2 import Geometry
from database import Base

class Bus(Base):
    __tablename__ = "buses"
    
    bus_id = Column(String(20), primary_key=True)
    registration_number = Column(String(20), unique=True, nullable=False)
    model = Column(String(50))
    capacity = Column(Integer)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    trips = relationship("Trip", back_populates="bus")
    gps_logs = relationship("GPSLog", back_populates="bus")

class Route(Base):
    __tablename__ = "routes"
    
    route_id = Column(String(20), primary_key=True)
    route_number = Column(String(10), nullable=False)
    route_name = Column(String(100))
    origin = Column(String(100))
    destination = Column(String(100))
    route_geometry = Column(Geometry('LINESTRING', srid=4326))
    distance_km = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    trips = relationship("Trip", back_populates="route")
    route_stops = relationship("RouteStop", back_populates="route")

class Stop(Base):
    __tablename__ = "stops"
    
    stop_id = Column(String(20), primary_key=True)
    stop_name = Column(String(100), nullable=False)
    location = Column(Geometry('POINT', srid=4326))
    address = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    route_stops = relationship("RouteStop", back_populates="stop")
    stop_events = relationship("StopEvent", back_populates="stop")

class RouteStop(Base):
    __tablename__ = "route_stops"
    
    route_id = Column(String(20), ForeignKey("routes.route_id"), primary_key=True)
    stop_id = Column(String(20), ForeignKey("stops.stop_id"), primary_key=True)
    stop_sequence = Column(Integer, nullable=False)
    distance_from_start_km = Column(Float)
    avg_time_from_start_min = Column(Integer)
    
    route = relationship("Route", back_populates="route_stops")
    stop = relationship("Stop", back_populates="route_stops")

class Trip(Base):
    __tablename__ = "trips"
    
    trip_id = Column(String(30), primary_key=True)
    route_id = Column(String(20), ForeignKey("routes.route_id"))
    bus_id = Column(String(20), ForeignKey("buses.bus_id"))
    trip_date = Column(Date, nullable=False)
    scheduled_start_time = Column(Time, nullable=False)
    actual_start_time = Column(Time)
    scheduled_end_time = Column(Time)
    actual_end_time = Column(Time)
    status = Column(String(20), default="scheduled")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    bus = relationship("Bus", back_populates="trips")
    route = relationship("Route", back_populates="trips")
    gps_logs = relationship("GPSLog", back_populates="trip")
    stop_events = relationship("StopEvent", back_populates="trip")
    
    __table_args__ = (
        Index('idx_trips_status_date', 'status', 'trip_date'),
    )

class GPSLog(Base):
    __tablename__ = "gps_logs"
    
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    bus_id = Column(String(20), ForeignKey("buses.bus_id"))
    trip_id = Column(String(30), ForeignKey("trips.trip_id"))
    timestamp = Column(DateTime, nullable=False)
    location = Column(Geometry('POINT', srid=4326))
    speed = Column(Float)
    heading = Column(Float)
    accuracy = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    bus = relationship("Bus", back_populates="gps_logs")
    trip = relationship("Trip", back_populates="gps_logs")
    
    __table_args__ = (
        Index('idx_gps_logs_bus_timestamp', 'bus_id', 'timestamp'),
        Index('idx_gps_logs_trip', 'trip_id'),
    )

class StopEvent(Base):
    __tablename__ = "stop_events"
    
    event_id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(String(30), ForeignKey("trips.trip_id"))
    stop_id = Column(String(20), ForeignKey("stops.stop_id"))
    scheduled_arrival = Column(Time)
    actual_arrival = Column(DateTime)
    actual_departure = Column(DateTime)
    delay_minutes = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    trip = relationship("Trip", back_populates="stop_events")
    stop = relationship("Stop", back_populates="stop_events")
    
    __table_args__ = (
        Index('idx_stop_events_trip', 'trip_id'),
    )

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(String(30), primary_key=True)
    phone_number = Column(String(15), unique=True)
    email = Column(String(100))
    hashed_password = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    favorites = relationship("FavoriteRoute", back_populates="user")

class FavoriteRoute(Base):
    __tablename__ = "favorite_routes"
    
    user_id = Column(String(30), ForeignKey("users.user_id"), primary_key=True)
    route_id = Column(String(20), ForeignKey("routes.route_id"), primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="favorites")
