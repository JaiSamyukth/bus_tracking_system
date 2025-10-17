# ETM Module - Bus GPS Tracking

Software module to run on Electronic Ticketing Machines (ETMs) for collecting and transmitting GPS data to the backend server.

## Features

- Real-time GPS data collection (5-15 second intervals)
- Automatic retry with exponential backoff
- Offline queue for network failures (stores up to 1000 records)
- Minimal resource usage
- Non-intrusive to existing ticketing software
- Configurable via environment variables

## Requirements

- Python 3.8+
- GPS module (GPSD daemon) or mock data for testing
- 4G/Internet connectivity
- Linux-based ETM OS

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit configuration
nano .env
```

## Configuration

Edit `.env` file:

```
BUS_ID=KA01-1234           # Unique bus identifier
ROUTE_ID=RT-500K           # Route assigned to bus
API_BASE_URL=https://api.bustracking.gov.in  # Backend server URL
API_KEY=your-api-key-here  # API authentication key
GPS_UPDATE_INTERVAL=10     # Update interval in seconds (5-15 recommended)
OFFLINE_QUEUE_MAX_SIZE=1000
LOG_LEVEL=INFO
```

## Usage

### Production Mode (with real GPS)

```bash
python main.py --trip-id TRP-123456
```

### Testing Mode (with mock GPS data)

```bash
python main.py --mock-gps
```

### Run as System Service

Create systemd service file `/etc/systemd/system/etm-gps.service`:

```ini
[Unit]
Description=ETM GPS Tracking Service
After=network.target gpsd.service

[Service]
Type=simple
User=etm
WorkingDirectory=/opt/etm-module
ExecStart=/usr/bin/python3 /opt/etm-module/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable etm-gps
sudo systemctl start etm-gps
sudo systemctl status etm-gps
```

## Data Format

GPS data sent to backend:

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
  "altitude": 920.0,
  "satellites": 8
}
```

## Offline Queue

When network is unavailable:
- GPS data is stored in local SQLite database
- Maximum 1000 records (configurable)
- Automatically transmitted when connection restored
- FIFO queue (oldest data sent first)

## Logs

View service logs:

```bash
# Real-time logs
sudo journalctl -u etm-gps -f

# Last 100 lines
sudo journalctl -u etm-gps -n 100
```

## Troubleshooting

### GPS Not Working

```bash
# Check GPSD status
sudo systemctl status gpsd

# Test GPS manually
cgps -s

# If no GPS, use mock data for testing
python main.py --mock-gps
```

### Network Issues

- Check offline queue: The service automatically queues data when network is down
- Queue size is logged periodically
- Check API connectivity: `curl -H "X-API-Key: YOUR_KEY" https://api.bustracking.gov.in/api/v1/health`

### High Resource Usage

- Increase `GPS_UPDATE_INTERVAL` to 15 seconds
- Check log level (set to `WARNING` or `ERROR` in production)

## Integration with Ticketing Software

The ETM module runs independently but can receive trip information from ticketing software:

```python
# Example integration in ticketing software
import requests

def start_new_trip(bus_id, route_id, trip_id):
    # Notify ETM service about new trip
    etm_api = "http://localhost:5555/set_trip"
    requests.post(etm_api, json={"trip_id": trip_id})
```

## Security

- All communication over HTTPS
- API key authentication
- No sensitive data stored locally
- GPS data encrypted in transit

## Performance

- CPU usage: <2%
- Memory usage: <50MB
- Network usage: ~1KB per update (compressed)
- Battery impact: Minimal (GPS already used by device)

## License

Government Use
