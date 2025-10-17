# System Architecture Documentation

## Overview

This document describes the technical architecture of the Real-Time Bus Tracking System designed for Indian public transport.

## Design Goals

1. **Cost-Effective**: Leverage existing ETM hardware
2. **Low Latency**: Real-time updates with <2s delay
3. **Scalability**: Support 1000+ buses per city
4. **Reliability**: 99.5% uptime, graceful degradation
5. **Security**: End-to-end encryption, secure APIs
6. **Network Resilience**: Work in low connectivity scenarios

## Component Architecture

### 1. ETM Module

**Purpose**: Collect GPS data and transmit to backend server

**Technology**: Python 3.8+

**Key Components**:
- `gps_collector.py`: Interface with GPS module (GPSD/serial)
- `data_transmitter.py`: HTTPS POST to backend with retry logic
- `queue_manager.py`: Local SQLite queue for offline scenarios
- `config_manager.py`: Remote configuration updates

**Data Collection Interval**: 5-15 seconds (configurable)

**Data Transmitted**:
```json
{
  "bus_id": "KA01-1234",
  "route_id": "RT-500K",
  "trip_id": "TRP-123456",
  "timestamp": "2024-01-15T10:30:45Z",
  "location": {
    "latitude": 12.9716,
    "longitude": 77.5946,
    "accuracy": 5.0
  },
  "speed": 35.5,
  "heading": 270.0,
  "occupancy": 65
}
```

**Network Handling**:
- Automatic retry with exponential backoff
- Local queue (max 1000 records)
- Batch transmission when connection restored
- Compression (gzip) to reduce data usage

### 2. Backend Server

**Purpose**: Central data processing, ETA calculation, API serving

**Technology**: FastAPI (Python), PostgreSQL, Redis

**Architecture Pattern**: Microservices-ready monolith

#### 2.1 API Layer

**Endpoints**:

**ETM Endpoints**:
- `POST /api/v1/etm/location` - Receive GPS data from ETM
- `GET /api/v1/etm/config/{bus_id}` - Get configuration

**Passenger Endpoints**:
- `GET /api/v1/routes` - List all routes
- `GET /api/v1/routes/{route_id}/buses` - Active buses on route
- `GET /api/v1/stops/{stop_id}/eta` - ETA for buses at stop
- `GET /api/v1/buses/{bus_id}/location` - Real-time bus location
- `POST /api/v1/users/favorites` - Save favorite routes

**Admin Endpoints**:
- `GET /api/v1/admin/fleet/status` - Fleet overview
- `GET /api/v1/admin/analytics/delays` - Delay analytics
- `GET /api/v1/admin/buses/{bus_id}/history` - Trip history

**WebSocket Endpoints**:
- `WS /ws/passenger` - Real-time updates for passengers
- `WS /ws/admin` - Real-time updates for admin dashboard

#### 2.2 Data Processing Pipeline

```
ETM Data → Validation → Redis Queue → Processing Worker → Database
                                    ↓
                              ETA Calculation
                                    ↓
                              WebSocket Broadcast
```

**Processing Steps**:
1. Validate GPS coordinates and bus_id
2. Check for route deviation
3. Update current location in Redis cache
4. Store in PostgreSQL (batch insert every 30s)
5. Trigger ETA recalculation
6. Broadcast to connected WebSocket clients

#### 2.3 ETA Calculation Engine

**Algorithm**:
```
ETA = Distance to Stop / Average Speed + Historical Delay Factor + Traffic Factor
```

**Inputs**:
- Current bus location (lat, lng)
- Destination stop location
- Current speed and heading
- Historical average speed for route segment
- Time of day factor
- Day of week factor
- Weather data (optional)

**Process**:
1. Calculate remaining distance using route geometry (not straight line)
2. Segment route into sections with historical speed data
3. Calculate time for each segment
4. Apply time-of-day adjustment (peak hours slower)
5. Add buffer for stops (dwell time)
6. Return ETA with confidence level

**Optimization**:
- Pre-calculated route distances stored in database
- Redis cache for recent calculations
- Update only when bus moves significantly (>50m)

#### 2.4 Geofencing

**Purpose**: Detect when bus arrives at stop

**Implementation**:
- Each stop has circular geofence (radius: 100m)
- Check if bus location within geofence
- Trigger "Bus Arriving" notification
- Update actual arrival time for analytics

### 3. Database Schema

**Technology**: PostgreSQL 14+ with PostGIS extension

**Key Tables**:

```sql
-- Buses
CREATE TABLE buses (
    bus_id VARCHAR(20) PRIMARY KEY,
    registration_number VARCHAR(20) UNIQUE NOT NULL,
    model VARCHAR(50),
    capacity INTEGER,
    status VARCHAR(20), -- active, maintenance, retired
    created_at TIMESTAMP DEFAULT NOW()
);

-- Routes
CREATE TABLE routes (
    route_id VARCHAR(20) PRIMARY KEY,
    route_number VARCHAR(10) NOT NULL,
    route_name VARCHAR(100),
    origin VARCHAR(100),
    destination VARCHAR(100),
    route_geometry GEOMETRY(LINESTRING, 4326), -- PostGIS
    distance_km DECIMAL(6,2),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Stops
CREATE TABLE stops (
    stop_id VARCHAR(20) PRIMARY KEY,
    stop_name VARCHAR(100) NOT NULL,
    location GEOMETRY(POINT, 4326), -- PostGIS
    address TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Route Stops (Junction table)
CREATE TABLE route_stops (
    route_id VARCHAR(20) REFERENCES routes(route_id),
    stop_id VARCHAR(20) REFERENCES stops(stop_id),
    stop_sequence INTEGER NOT NULL,
    distance_from_start_km DECIMAL(6,2),
    avg_time_from_start_min INTEGER,
    PRIMARY KEY (route_id, stop_id)
);

-- Trips (Daily schedules)
CREATE TABLE trips (
    trip_id VARCHAR(30) PRIMARY KEY,
    route_id VARCHAR(20) REFERENCES routes(route_id),
    bus_id VARCHAR(20) REFERENCES buses(bus_id),
    trip_date DATE NOT NULL,
    scheduled_start_time TIME NOT NULL,
    actual_start_time TIME,
    scheduled_end_time TIME,
    actual_end_time TIME,
    status VARCHAR(20), -- scheduled, active, completed, cancelled
    created_at TIMESTAMP DEFAULT NOW()
);

-- GPS Logs (Partitioned by date)
CREATE TABLE gps_logs (
    log_id BIGSERIAL,
    bus_id VARCHAR(20) REFERENCES buses(bus_id),
    trip_id VARCHAR(30) REFERENCES trips(trip_id),
    timestamp TIMESTAMP NOT NULL,
    location GEOMETRY(POINT, 4326),
    speed DECIMAL(5,2), -- km/h
    heading DECIMAL(5,2), -- degrees
    accuracy DECIMAL(5,2), -- meters
    created_at TIMESTAMP DEFAULT NOW()
) PARTITION BY RANGE (timestamp);

-- Stop Events (Bus arrival/departure at stops)
CREATE TABLE stop_events (
    event_id BIGSERIAL PRIMARY KEY,
    trip_id VARCHAR(30) REFERENCES trips(trip_id),
    stop_id VARCHAR(20) REFERENCES stops(stop_id),
    scheduled_arrival TIME,
    actual_arrival TIMESTAMP,
    actual_departure TIMESTAMP,
    delay_minutes INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Users (for passenger app)
CREATE TABLE users (
    user_id VARCHAR(30) PRIMARY KEY,
    phone_number VARCHAR(15) UNIQUE,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Favorite Routes
CREATE TABLE favorite_routes (
    user_id VARCHAR(30) REFERENCES users(user_id),
    route_id VARCHAR(20) REFERENCES routes(route_id),
    created_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (user_id, route_id)
);

-- Indexes for performance
CREATE INDEX idx_gps_logs_bus_timestamp ON gps_logs(bus_id, timestamp DESC);
CREATE INDEX idx_gps_logs_trip ON gps_logs(trip_id);
CREATE INDEX idx_trips_status_date ON trips(status, trip_date);
CREATE INDEX idx_stop_events_trip ON stop_events(trip_id);
CREATE INDEX idx_routes_geometry ON routes USING GIST(route_geometry);
CREATE INDEX idx_stops_location ON stops USING GIST(location);
```

### 4. Redis Cache Structure

**Purpose**: Ultra-low latency data access

**Key-Value Structure**:

```
# Current bus locations (TTL: 60s)
bus:location:{bus_id} → {lat, lng, speed, heading, timestamp}

# Active buses on route (TTL: 30s)
route:buses:{route_id} → [bus_id1, bus_id2, ...]

# ETA cache (TTL: 15s)
eta:{stop_id}:{bus_id} → {eta_seconds, confidence, calculated_at}

# Trip status (TTL: 3600s)
trip:status:{trip_id} → {bus_id, route_id, status, current_stop}

# Rate limiting
ratelimit:etm:{bus_id} → counter (TTL: 60s)
```

### 5. Passenger App

**Technology**: React.js 18+ (Create React App / Vite)

**Key Features**:
- Progressive Web App (PWA) - installable on mobile
- Responsive design (mobile-first)
- Offline capability with Service Worker
- Push notifications (via FCM/APNS)

**Pages**:
1. Home - Search routes/stops
2. Route View - Route map with active buses
3. Stop View - Buses arriving at stop with ETAs
4. Favorites - Saved routes
5. Notifications - Bus alerts

**State Management**: React Context + React Query for API calls

**Map Library**: Leaflet (open-source, works offline)

**Real-time Updates**: Socket.IO client for WebSocket connection

### 6. Admin Dashboard

**Technology**: React.js with admin template (e.g., React-Admin, Ant Design)

**Key Features**:
- Fleet map view (all buses real-time)
- Performance metrics dashboard
- Historical analytics and reports
- Bus/route/stop management (CRUD)
- Alert system for anomalies

**Visualizations**: 
- Recharts for graphs
- Heatmaps for delay patterns
- Route performance comparison

### 7. Security Architecture

**Authentication & Authorization**:
- ETM: API Key authentication (pre-shared, rotated monthly)
- Passenger App: Optional (JWT for favorites/notifications)
- Admin: JWT with role-based access control (RBAC)

**Data Security**:
- All APIs over HTTPS (TLS 1.3)
- WebSocket over WSS
- Database connections encrypted
- Secrets in environment variables (never in code)
- Rate limiting on all endpoints

**API Rate Limits**:
- ETM: 20 requests/min per bus
- Passenger: 60 requests/min per IP
- Admin: 300 requests/min per user

### 8. Deployment Architecture

**Cloud Provider**: AWS/GCP/Azure or on-premise

**Components**:
```
┌─────────────────────────────────────────┐
│         Load Balancer (nginx)           │
│            (SSL Termination)            │
└────────────┬────────────────────────────┘
             │
      ┌──────┴──────┐
      ↓             ↓
┌──────────┐  ┌──────────┐
│ FastAPI  │  │ FastAPI  │  (Auto-scaling)
│ Instance │  │ Instance │
└────┬─────┘  └────┬─────┘
     │             │
     └──────┬──────┘
            ↓
     ┌─────────────┐
     │ PostgreSQL  │  (Primary + Replica)
     └─────────────┘
            ↓
     ┌─────────────┐
     │   Redis     │  (Cluster mode)
     └─────────────┘
```

**Static Assets**: CDN (CloudFront/Cloudflare)

**Monitoring**: 
- Prometheus + Grafana for metrics
- ELK Stack for logs
- Uptime monitoring

### 9. Performance Specifications

**Expected Performance**:
- ETM to Backend latency: <1s (4G network)
- Backend to Passenger App latency: <500ms
- ETA calculation time: <100ms
- WebSocket broadcast: <200ms
- Support 1000 concurrent buses: Yes
- Support 10,000 concurrent users: Yes

**Database Performance**:
- GPS logs: 200 inserts/second
- Queries: <50ms (with proper indexing)
- Partitioning: Monthly for gps_logs table

### 10. Scalability Plan

**Horizontal Scaling**:
- Add more FastAPI instances behind load balancer
- PostgreSQL read replicas for analytics
- Redis cluster for distributed cache

**Vertical Scaling**:
- Increase server resources as needed
- Database optimization (query tuning, indexes)

**Data Archival**:
- Archive GPS logs older than 3 months to cold storage
- Keep aggregated data for analytics

## Conclusion

This architecture provides a robust, scalable, and cost-effective solution for real-time bus tracking leveraging existing ETM infrastructure. The design prioritizes low latency, reliability, and ease of deployment for Indian public transport systems.
