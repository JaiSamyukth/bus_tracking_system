from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date, time

class LocationData(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    accuracy: Optional[float] = Field(None, ge=0)

class ETMLocationRequest(BaseModel):
    bus_id: str
    route_id: str
    trip_id: Optional[str] = None
    timestamp: datetime
    location: LocationData
    speed: Optional[float] = Field(None, ge=0)
    heading: Optional[float] = Field(None, ge=0, le=360)
    altitude: Optional[float] = None
    satellites: Optional[int] = None

class ETMLocationResponse(BaseModel):
    status: str
    message: str
    timestamp: datetime

class BusLocation(BaseModel):
    bus_id: str
    route_id: str
    trip_id: Optional[str]
    latitude: float
    longitude: float
    speed: Optional[float]
    heading: Optional[float]
    timestamp: datetime
    last_updated: datetime

class ETAResponse(BaseModel):
    stop_id: str
    stop_name: str
    bus_id: str
    route_id: str
    eta_seconds: int
    eta_minutes: int
    distance_km: float
    confidence: float
    last_updated: datetime

class BusBasic(BaseModel):
    bus_id: str
    registration_number: str
    capacity: Optional[int]
    status: str

class RouteBasic(BaseModel):
    route_id: str
    route_number: str
    route_name: str
    origin: str
    destination: str
    distance_km: Optional[float]

class StopBasic(BaseModel):
    stop_id: str
    stop_name: str
    latitude: float
    longitude: float
    stop_sequence: Optional[int] = None

class RouteDetail(RouteBasic):
    stops: List[StopBasic] = []

class ActiveBusOnRoute(BaseModel):
    bus_id: str
    registration_number: str
    latitude: float
    longitude: float
    speed: Optional[float]
    heading: Optional[float]
    last_updated: datetime

class TripBasic(BaseModel):
    trip_id: str
    route_id: str
    bus_id: str
    trip_date: date
    scheduled_start_time: time
    status: str

class StopETAs(BaseModel):
    stop_id: str
    stop_name: str
    latitude: float
    longitude: float
    buses: List[ETAResponse] = []

class FleetStatus(BaseModel):
    total_buses: int
    active_buses: int
    idle_buses: int
    maintenance_buses: int
    on_time_percentage: float
    avg_delay_minutes: float

class AdminBusStatus(BaseModel):
    bus_id: str
    registration_number: str
    route_number: Optional[str]
    status: str
    latitude: Optional[float]
    longitude: Optional[float]
    speed: Optional[float]
    last_updated: Optional[datetime]
    delay_minutes: Optional[int]

class UserCreate(BaseModel):
    phone_number: Optional[str] = None
    email: Optional[str] = None
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class FavoriteRouteRequest(BaseModel):
    route_id: str

class Config:
    from_attributes = True
