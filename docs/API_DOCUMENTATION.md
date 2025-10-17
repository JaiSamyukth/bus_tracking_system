# API Documentation

Complete API reference for the Bus Tracking System.

## Base URL

```
Production: https://api.bustracking.gov.in
Development: http://localhost:8000
```

## Authentication

### ETM Endpoints

**Header Required:**
```
X-API-Key: your-etm-api-key
```

### Admin Endpoints

**Header Required:**
```
Authorization: Bearer <jwt-token>
```

Get token via login endpoint.

## Endpoints

### Public Endpoints

#### Health Check

```http
GET /api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:45.000Z",
  "websocket_connections": 45
}
```

#### List All Routes

```http
GET /api/v1/routes
```

**Response:**
```json
[
  {
    "route_id": "RT-500K",
    "route_number": "500K",
    "route_name": "Kempegowda - Hebbal",
    "origin": "Kempegowda Bus Station",
    "destination": "Hebbal",
    "distance_km": 15.5
  }
]
```

#### Get Route Details

```http
GET /api/v1/routes/{route_id}
```

**Response:**
```json
{
  "route_id": "RT-500K",
  "route_number": "500K",
  "route_name": "Kempegowda - Hebbal",
  "origin": "Kempegowda Bus Station",
  "destination": "Hebbal",
  "distance_km": 15.5,
  "stops": [
    {
      "stop_id": "STP-001",
      "stop_name": "Kempegowda Bus Station",
      "latitude": 12.9776,
      "longitude": 77.5716,
      "stop_sequence": 1
    }
  ]
}
```

#### Get Active Buses on Route

```http
GET /api/v1/routes/{route_id}/buses
```

**Response:**
```json
[
  {
    "bus_id": "KA01-1001",
    "registration_number": "KA01AB1001",
    "latitude": 12.9716,
    "longitude": 77.5946,
    "speed": 35.5,
    "heading": 270.0,
    "last_updated": "2024-01-15T10:30:45.000Z"
  }
]
```

#### Get ETAs at Stop

```http
GET /api/v1/stops/{stop_id}/eta
```

**Response:**
```json
{
  "stop_id": "STP-001",
  "stop_name": "Kempegowda Bus Station",
  "latitude": 12.9776,
  "longitude": 77.5716,
  "buses": [
    {
      "stop_id": "STP-001",
      "stop_name": "Kempegowda Bus Station",
      "bus_id": "KA01-1001",
      "route_id": "RT-500K",
      "eta_seconds": 300,
      "eta_minutes": 5,
      "distance_km": 2.5,
      "confidence": 0.85,
      "last_updated": "2024-01-15T10:30:45.000Z"
    }
  ]
}
```

#### Get Bus Location

```http
GET /api/v1/buses/{bus_id}/location
```

**Response:**
```json
{
  "bus_id": "KA01-1001",
  "route_id": "RT-500K",
  "trip_id": "TRP-20240115-001",
  "latitude": 12.9716,
  "longitude": 77.5946,
  "speed": 35.5,
  "heading": 270.0,
  "timestamp": "2024-01-15T10:30:45.000Z",
  "last_updated": "2024-01-15T10:30:45.000Z"
}
```

### ETM Endpoints

#### Send Location Data

```http
POST /api/v1/etm/location
```

**Headers:**
```
X-API-Key: your-etm-api-key
Content-Type: application/json
```

**Request Body:**
```json
{
  "bus_id": "KA01-1001",
  "route_id": "RT-500K",
  "trip_id": "TRP-20240115-001",
  "timestamp": "2024-01-15T10:30:45Z",
  "location": {
    "latitude": 12.9716,
    "longitude": 77.5946,
    "accuracy": 5.0
  },
  "speed": 35.5,
  "heading": 270.0,
  "altitude": 920.0,
  "satellites": 8
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Location data received",
  "timestamp": "2024-01-15T10:30:45.000Z"
}
```

**Error Responses:**

*401 Unauthorized:*
```json
{
  "detail": "Invalid API Key"
}
```

*429 Too Many Requests:*
```json
{
  "detail": "Rate limit exceeded"
}
```

### Admin Endpoints

#### Get Fleet Status

```http
GET /api/v1/admin/fleet/status
```

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
{
  "total_buses": 150,
  "active_buses": 85,
  "idle_buses": 60,
  "maintenance_buses": 5,
  "on_time_percentage": 84.5,
  "avg_delay_minutes": 6.2
}
```

#### Get All Buses Status

```http
GET /api/v1/admin/buses
```

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
[
  {
    "bus_id": "KA01-1001",
    "registration_number": "KA01AB1001",
    "route_number": "500K",
    "status": "active",
    "latitude": 12.9716,
    "longitude": 77.5946,
    "speed": 35.5,
    "last_updated": "2024-01-15T10:30:45.000Z",
    "delay_minutes": null
  }
]
```

## WebSocket API

### Passenger WebSocket

```
wss://api.bustracking.gov.in/ws/passenger
```

#### Messages Received

**Location Update:**
```json
{
  "type": "location_update",
  "data": {
    "bus_id": "KA01-1001",
    "route_id": "RT-500K",
    "latitude": 12.9716,
    "longitude": 77.5946,
    "speed": 35.5,
    "heading": 270.0,
    "timestamp": "2024-01-15T10:30:45Z"
  }
}
```

**ETA Update:**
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

**Bus Arrival:**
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

### Admin WebSocket

```
wss://api.bustracking.gov.in/ws/admin
```

Same messages as passenger WebSocket, plus:

**Admin Alert:**
```json
{
  "type": "admin_alert",
  "data": {
    "severity": "warning",
    "message": "Bus KA01-1001 delayed by 15 minutes",
    "bus_id": "KA01-1001",
    "timestamp": "2024-01-15T10:30:45Z"
  }
}
```

## Rate Limits

- **ETM devices**: 20 requests/minute per bus
- **Public API**: 60 requests/minute per IP
- **Admin API**: 300 requests/minute per user

## Error Codes

| Code | Description |
|------|-------------|
| 200  | Success |
| 400  | Bad Request |
| 401  | Unauthorized |
| 403  | Forbidden |
| 404  | Not Found |
| 429  | Too Many Requests |
| 500  | Internal Server Error |

## Postman Collection

Import the Postman collection for testing:

[Download Collection](#)

## Code Examples

### Python

```python
import requests

# Get routes
response = requests.get('https://api.bustracking.gov.in/api/v1/routes')
routes = response.json()

# Send ETM location
headers = {
    'X-API-Key': 'your-api-key',
    'Content-Type': 'application/json'
}
data = {
    'bus_id': 'KA01-1001',
    'route_id': 'RT-500K',
    'timestamp': '2024-01-15T10:30:45Z',
    'location': {
        'latitude': 12.9716,
        'longitude': 77.5946,
        'accuracy': 5.0
    },
    'speed': 35.5
}
response = requests.post(
    'https://api.bustracking.gov.in/api/v1/etm/location',
    headers=headers,
    json=data
)
```

### JavaScript

```javascript
// Get routes
fetch('https://api.bustracking.gov.in/api/v1/routes')
  .then(response => response.json())
  .then(data => console.log(data));

// WebSocket connection
const ws = new WebSocket('wss://api.bustracking.gov.in/ws/passenger');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log('Received:', message);
};
```

## Support

For API issues or questions:
- Email: dev@bustracking.gov.in
- Docs: https://docs.bustracking.gov.in
