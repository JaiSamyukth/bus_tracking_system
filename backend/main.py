from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query, status as http_status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, date
import logging

from database import get_db, engine, Base
from models import Bus, Route, Stop, RouteStop, Trip, GPSLog, StopEvent, User, FavoriteRoute
from schemas import *
from config import settings
from auth import verify_api_key, get_current_user, get_current_admin_user, get_password_hash, create_access_token, verify_password
from redis_client import redis_client
from eta_calculator import ETACalculator
from websocket_manager import ws_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Bus Tracking System API",
    description="Real-time bus tracking system for public transport",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "Bus Tracking System API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "websocket_connections": ws_manager.get_connection_count()
    }

@app.post("/api/v1/etm/location", response_model=ETMLocationResponse)
async def receive_etm_location(
    location_data: ETMLocationRequest,
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """Receive GPS location data from ETM devices."""
    try:
        if not redis_client.check_rate_limit(f"etm:{location_data.bus_id}", max_requests=20):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        location_cache = {
            "bus_id": location_data.bus_id,
            "route_id": location_data.route_id,
            "trip_id": location_data.trip_id,
            "latitude": location_data.location.latitude,
            "longitude": location_data.location.longitude,
            "speed": location_data.speed,
            "heading": location_data.heading,
            "timestamp": location_data.timestamp.isoformat(),
            "last_updated": datetime.utcnow().isoformat()
        }
        redis_client.set_bus_location(location_data.bus_id, location_cache, ttl=60)
        
        await ws_manager.send_location_update(location_cache)
        
        gps_log = GPSLog(
            bus_id=location_data.bus_id,
            trip_id=location_data.trip_id,
            timestamp=location_data.timestamp,
            location=f"POINT({location_data.location.longitude} {location_data.location.latitude})",
            speed=location_data.speed,
            heading=location_data.heading,
            accuracy=location_data.location.accuracy
        )
        db.add(gps_log)
        db.commit()
        
        if location_data.trip_id:
            eta_calculator = ETACalculator(db)
            
            route_stops = db.query(RouteStop).filter(
                RouteStop.route_id == location_data.route_id
            ).all()
            
            for rs in route_stops[:3]:
                eta_data = eta_calculator.calculate_eta(
                    location_data.bus_id,
                    location_data.location.latitude,
                    location_data.location.longitude,
                    location_data.speed or 0,
                    rs.stop_id,
                    location_data.route_id
                )
                
                if eta_data:
                    await ws_manager.send_eta_update(eta_data)
                
                if eta_calculator.is_bus_at_stop(
                    location_data.location.latitude,
                    location_data.location.longitude,
                    rs.stop_id
                ):
                    arrival_data = {
                        "bus_id": location_data.bus_id,
                        "stop_id": rs.stop_id,
                        "trip_id": location_data.trip_id,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    await ws_manager.send_bus_arrival(arrival_data)
        
        return ETMLocationResponse(
            status="success",
            message="Location data received",
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Error processing ETM location: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/routes", response_model=List[RouteBasic])
def get_routes(db: Session = Depends(get_db)):
    """Get all routes."""
    routes = db.query(Route).all()
    return routes

@app.get("/api/v1/routes/{route_id}", response_model=RouteDetail)
def get_route_detail(route_id: str, db: Session = Depends(get_db)):
    """Get route details with stops."""
    route = db.query(Route).filter(Route.route_id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    
    route_stops = db.query(RouteStop, Stop).join(Stop).filter(
        RouteStop.route_id == route_id
    ).order_by(RouteStop.stop_sequence).all()
    
    stops_data = []
    for rs, stop in route_stops:
        try:
            from geoalchemy2.shape import to_shape
            point = to_shape(stop.location)
            stops_data.append(StopBasic(
                stop_id=stop.stop_id,
                stop_name=stop.stop_name,
                latitude=point.y,
                longitude=point.x,
                stop_sequence=rs.stop_sequence
            ))
        except:
            pass
    
    return RouteDetail(
        route_id=route.route_id,
        route_number=route.route_number,
        route_name=route.route_name,
        origin=route.origin,
        destination=route.destination,
        distance_km=route.distance_km,
        stops=stops_data
    )

@app.get("/api/v1/routes/{route_id}/buses", response_model=List[ActiveBusOnRoute])
def get_active_buses_on_route(route_id: str, db: Session = Depends(get_db)):
    """Get active buses on a specific route."""
    trips = db.query(Trip).filter(
        Trip.route_id == route_id,
        Trip.status == "active"
    ).all()
    
    active_buses = []
    for trip in trips:
        location_data = redis_client.get_bus_location(trip.bus_id)
        if location_data:
            bus = db.query(Bus).filter(Bus.bus_id == trip.bus_id).first()
            if bus:
                active_buses.append(ActiveBusOnRoute(
                    bus_id=bus.bus_id,
                    registration_number=bus.registration_number,
                    latitude=location_data["latitude"],
                    longitude=location_data["longitude"],
                    speed=location_data.get("speed"),
                    heading=location_data.get("heading"),
                    last_updated=datetime.fromisoformat(location_data["last_updated"])
                ))
    
    return active_buses

@app.get("/api/v1/stops/{stop_id}/eta", response_model=StopETAs)
def get_stop_eta(stop_id: str, db: Session = Depends(get_db)):
    """Get ETAs for buses arriving at a specific stop."""
    stop = db.query(Stop).filter(Stop.stop_id == stop_id).first()
    if not stop:
        raise HTTPException(status_code=404, detail="Stop not found")
    
    route_stops = db.query(RouteStop).filter(RouteStop.stop_id == stop_id).all()
    
    etas = []
    for rs in route_stops:
        cached_buses = redis_client.get_route_buses(rs.route_id)
        if cached_buses:
            for bus_id in cached_buses:
                eta_data = redis_client.get_eta(stop_id, bus_id)
                if eta_data:
                    stop_query = db.query(Stop).filter(Stop.stop_id == stop_id).first()
                    etas.append(ETAResponse(
                        stop_id=stop_id,
                        stop_name=stop_query.stop_name,
                        bus_id=eta_data["bus_id"],
                        route_id=rs.route_id,
                        eta_seconds=eta_data["eta_seconds"],
                        eta_minutes=eta_data["eta_minutes"],
                        distance_km=eta_data["distance_km"],
                        confidence=eta_data["confidence"],
                        last_updated=datetime.fromisoformat(eta_data["calculated_at"])
                    ))
    
    try:
        from geoalchemy2.shape import to_shape
        point = to_shape(stop.location)
        stop_lat, stop_lon = point.y, point.x
    except:
        stop_lat, stop_lon = 0.0, 0.0
    
    return StopETAs(
        stop_id=stop.stop_id,
        stop_name=stop.stop_name,
        latitude=stop_lat,
        longitude=stop_lon,
        buses=etas
    )

@app.get("/api/v1/buses/{bus_id}/location", response_model=BusLocation)
def get_bus_location(bus_id: str, db: Session = Depends(get_db)):
    """Get current location of a specific bus."""
    location_data = redis_client.get_bus_location(bus_id)
    if not location_data:
        raise HTTPException(status_code=404, detail="Bus location not available")
    
    return BusLocation(**location_data)

@app.get("/api/v1/admin/fleet/status", response_model=FleetStatus)
def get_fleet_status(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get overall fleet status (admin only)."""
    total_buses = db.query(func.count(Bus.bus_id)).scalar()
    
    active_trips = db.query(Trip).filter(Trip.status == "active").all()
    active_buses = len(active_trips)
    
    idle_buses = total_buses - active_buses
    
    maintenance_buses = db.query(func.count(Bus.bus_id)).filter(
        Bus.status == "maintenance"
    ).scalar()
    
    recent_events = db.query(StopEvent).filter(
        StopEvent.actual_arrival.isnot(None),
        StopEvent.scheduled_arrival.isnot(None)
    ).limit(100).all()
    
    if recent_events:
        on_time = sum(1 for e in recent_events if abs(e.delay_minutes or 0) <= 5)
        on_time_percentage = (on_time / len(recent_events)) * 100
        avg_delay = sum(abs(e.delay_minutes or 0) for e in recent_events) / len(recent_events)
    else:
        on_time_percentage = 100.0
        avg_delay = 0.0
    
    return FleetStatus(
        total_buses=total_buses,
        active_buses=active_buses,
        idle_buses=idle_buses,
        maintenance_buses=maintenance_buses,
        on_time_percentage=round(on_time_percentage, 1),
        avg_delay_minutes=round(avg_delay, 1)
    )

@app.get("/api/v1/admin/buses", response_model=List[AdminBusStatus])
def get_all_buses_status(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get status of all buses (admin only)."""
    buses = db.query(Bus).all()
    bus_status_list = []
    
    for bus in buses:
        location_data = redis_client.get_bus_location(bus.bus_id)
        
        trip = db.query(Trip).filter(
            Trip.bus_id == bus.bus_id,
            Trip.status == "active"
        ).first()
        
        route_number = None
        if trip:
            route = db.query(Route).filter(Route.route_id == trip.route_id).first()
            route_number = route.route_number if route else None
        
        bus_status_list.append(AdminBusStatus(
            bus_id=bus.bus_id,
            registration_number=bus.registration_number,
            route_number=route_number,
            status=bus.status,
            latitude=location_data["latitude"] if location_data else None,
            longitude=location_data["longitude"] if location_data else None,
            speed=location_data.get("speed") if location_data else None,
            last_updated=datetime.fromisoformat(location_data["last_updated"]) if location_data else None,
            delay_minutes=None
        ))
    
    return bus_status_list

@app.websocket("/ws/passenger")
async def websocket_passenger(websocket: WebSocket):
    """WebSocket endpoint for passenger app real-time updates."""
    await ws_manager.connect(websocket, "passenger")
    try:
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received from passenger: {data}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "passenger")

@app.websocket("/ws/admin")
async def websocket_admin(websocket: WebSocket):
    """WebSocket endpoint for admin dashboard real-time updates."""
    await ws_manager.connect(websocket, "admin")
    try:
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received from admin: {data}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "admin")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
