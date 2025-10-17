# Quick Start Guide

Get the bus tracking system running in 10 minutes using Docker.

## Prerequisites

- Docker and Docker Compose installed
- Git (optional)
- 8GB RAM minimum

## Step 1: Get the Code

```bash
# If using git
git clone <repository-url>
cd Bus-Tracking-System

# Or extract the zip file and cd into it
```

## Step 2: Start Everything with Docker

```bash
docker-compose up -d
```

This will:
- Start PostgreSQL with PostGIS
- Start Redis
- Start Backend API
- Build and start Passenger App
- Build and start Admin Dashboard

## Step 3: Initialize Database

```bash
# Wait 10 seconds for database to be ready
docker exec -it bus-tracking-backend python init_db.py
```

When prompted, type `y` to create sample data.

## Step 4: Access the Applications

- **Passenger App**: http://localhost:3000
- **Admin Dashboard**: http://localhost:3001
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/api/v1/health

### Admin Login Credentials

```
Email: admin@bustracking.gov.in
Password: admin123
```

## Step 5: Test with Mock ETM

Open a new terminal:

```bash
cd etm-module
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
BUS_ID=KA01-1001
ROUTE_ID=RT-500K
API_BASE_URL=http://localhost:8000
API_KEY=dev-etm-key
GPS_UPDATE_INTERVAL=10
EOF

# Run with mock GPS data
python main.py --mock-gps
```

You should see:
- Mock GPS data being sent every 10 seconds
- Real-time updates in Passenger App (refresh route view)
- Bus appearing on Fleet Monitor in Admin Dashboard

## Troubleshooting

### Docker containers not starting

```bash
# Check logs
docker-compose logs backend
docker-compose logs postgres

# Restart
docker-compose down
docker-compose up -d
```

### Database connection error

```bash
# Recreate database
docker-compose down -v
docker-compose up -d
# Wait 10 seconds
docker exec -it bus-tracking-backend python init_db.py
```

### Port already in use

Edit `docker-compose.yml` and change ports:
```yaml
services:
  passenger-app:
    ports:
      - "3000:80"  # Change 3000 to another port like 3002
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **View Real-Time Tracking**: Open passenger app and navigate to a route
3. **Check Fleet Status**: Login to admin dashboard
4. **Add More Data**: Use the API to add buses, routes, and stops
5. **Deploy to Production**: See [DEPLOYMENT.md](docs/DEPLOYMENT.md)

## Stopping the System

```bash
docker-compose down
```

To also remove data volumes:

```bash
docker-compose down -v
```

## Manual Setup (Without Docker)

If you prefer manual setup, follow these guides:

1. [ETM Module Setup](etm-module/README.md)
2. [Backend Setup](backend/README.md)
3. [Passenger App Setup](passenger-app/README.md)
4. [Admin Dashboard Setup](admin-dashboard/README.md)

## Support

For issues, check the individual README files in each component folder.
