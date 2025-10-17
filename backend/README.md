# Backend Server - Bus Tracking System

FastAPI-based backend server with real-time GPS data processing, ETA calculation, and WebSocket support.

## Features

- RESTful APIs for all operations
- Real-time WebSocket server for live updates
- PostgreSQL with PostGIS for geospatial queries
- Redis caching for low-latency responses
- JWT authentication for users and admins
- API key authentication for ETM devices
- ETA calculation engine with traffic patterns
- Geofencing for stop arrival detection

## Requirements

- Python 3.8+
- PostgreSQL 14+ with PostGIS extension
- Redis 6+

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. PostgreSQL Setup

```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib postgis

# Create database and enable PostGIS
sudo -u postgres psql
CREATE DATABASE bus_tracking;
\c bus_tracking
CREATE EXTENSION postgis;
CREATE USER bususer WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE bus_tracking TO bususer;
\q
```

### 3. Redis Setup

```bash
# Install Redis (Ubuntu/Debian)
sudo apt install redis-server

# Start Redis
sudo systemctl start redis
sudo systemctl enable redis
```

### 4. Configuration

```bash
cp .env.example .env
nano .env
```

Edit `.env`:
```
DATABASE_URL=postgresql://bususer:yourpassword@localhost:5432/bus_tracking
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=generate-a-secure-random-key-here
API_KEY_ETM=your-etm-api-key
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

### 5. Initialize Database

```bash
python init_db.py
```

This will:
- Create all database tables
- Optionally create sample data (buses, routes, stops, trips)
- Create admin user (email: admin@bustracking.gov.in, password: admin123)

## Running the Server

### Development Mode

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Gunicorn (Recommended for Production)

```bash
pip install gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## API Documentation

Once the server is running, access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Public Endpoints

- `GET /` - Root endpoint
- `GET /api/v1/health` - Health check
- `GET /api/v1/routes` - List all routes
- `GET /api/v1/routes/{route_id}` - Get route details
- `GET /api/v1/routes/{route_id}/buses` - Active buses on route
- `GET /api/v1/stops/{stop_id}/eta` - ETAs at stop
- `GET /api/v1/buses/{bus_id}/location` - Bus location

### ETM Endpoints (Requires API Key)

- `POST /api/v1/etm/location` - Receive GPS data
- `GET /api/v1/etm/config/{bus_id}` - Get configuration

**Headers Required:**
```
X-API-Key: your-etm-api-key
```

### Admin Endpoints (Requires JWT Token)

- `GET /api/v1/admin/fleet/status` - Fleet overview
- `GET /api/v1/admin/buses` - All buses status

**Headers Required:**
```
Authorization: Bearer <jwt-token>
```

### WebSocket Endpoints

- `WS /ws/passenger` - Real-time updates for passengers
- `WS /ws/admin` - Real-time updates for admin

## WebSocket Message Format

### Location Update
```json
{
  "type": "location_update",
  "data": {
    "bus_id": "KA01-1001",
    "latitude": 12.9716,
    "longitude": 77.5946,
    "speed": 35.5,
    "heading": 270.0,
    "timestamp": "2024-01-15T10:30:45Z"
  }
}
```

### ETA Update
```json
{
  "type": "eta_update",
  "data": {
    "stop_id": "STP-001",
    "bus_id": "KA01-1001",
    "eta_minutes": 5,
    "confidence": 0.85
  }
}
```

### Bus Arrival
```json
{
  "type": "bus_arrival",
  "data": {
    "bus_id": "KA01-1001",
    "stop_id": "STP-001",
    "timestamp": "2024-01-15T10:30:45Z"
  }
}
```

## ETA Calculation

The ETA calculator considers:
- Current bus location and speed
- Historical speed data for route segments
- Time of day (peak hours adjustment)
- Number of remaining stops
- Stop dwell time

**Formula:**
```
ETA = (Distance / Avg Speed) × Traffic Factor + (Remaining Stops × Dwell Time)
```

## Performance Optimizations

### Database
- Indexes on frequently queried columns
- Connection pooling (20 connections, 40 max overflow)
- Partitioning for GPS logs table (by month)

### Redis Caching
- Bus locations: 60s TTL
- ETAs: 15s TTL
- Route buses: 30s TTL

### Rate Limiting
- ETM devices: 20 requests/min
- Public APIs: 60 requests/min
- Admin APIs: 300 requests/min

## Monitoring

### Logs

```bash
# View logs in development
# Logs are printed to stdout

# In production (with systemd)
sudo journalctl -u bus-tracking-api -f
```

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

## Database Migrations

Using Alembic for database migrations:

```bash
# Initialize Alembic (first time only)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=. --cov-report=html
```

## Deployment

### Using Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    gcc

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### Systemd Service

Create `/etc/systemd/system/bus-tracking-api.service`:

```ini
[Unit]
Description=Bus Tracking API
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/bus-tracking/backend
Environment="PATH=/opt/bus-tracking/backend/venv/bin"
ExecStart=/opt/bus-tracking/backend/venv/bin/gunicorn main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable bus-tracking-api
sudo systemctl start bus-tracking-api
```

### Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name api.bustracking.gov.in;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## Security

- All passwords hashed with bcrypt
- JWT tokens with expiration
- API key authentication for ETMs
- CORS configured for specific origins
- Rate limiting on all endpoints
- Input validation with Pydantic
- SQL injection protection (SQLAlchemy ORM)

## Troubleshooting

### Database Connection Error

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -h localhost -U bususer -d bus_tracking
```

### Redis Connection Error

```bash
# Check Redis status
sudo systemctl status redis

# Test connection
redis-cli ping
```

### High Memory Usage

- Reduce worker count
- Check for memory leaks in long-running connections
- Monitor database connection pool

## License

Government Use
