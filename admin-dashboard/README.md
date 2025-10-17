# Admin Dashboard - Bus Tracking System

Web-based admin dashboard for monitoring and managing the bus fleet.

## Features

- Fleet overview with real-time statistics
- Live bus tracking on interactive map
- Performance analytics and reports
- Delay analysis by time of day
- Route performance comparison
- JWT-based authentication

## Technology Stack

- React 18
- Material-UI (MUI)
- React Leaflet (maps)
- Recharts (data visualization)
- Axios (API calls)
- React Router (navigation)

## Installation

### 1. Install Dependencies

```bash
npm install
```

### 2. Configuration

```bash
cp .env.example .env
```

Edit `.env`:
```
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000/ws/admin
```

For production:
```
REACT_APP_API_BASE_URL=https://api.bustracking.gov.in
REACT_APP_WS_URL=wss://api.bustracking.gov.in/ws/admin
```

## Development

```bash
npm start
```

Dashboard will open at `http://localhost:3001`

## Build for Production

```bash
npm run build
```

Creates optimized build in `build/` folder.

## Default Credentials

```
Email: admin@bustracking.gov.in
Password: admin123
```

**Change these credentials in production!**

## Pages

### Login (`/login`)
- Secure authentication
- JWT token-based session

### Dashboard (`/`)
- Fleet overview statistics
- Total buses, active buses
- On-time percentage
- Average delay metrics
- Quick action buttons

### Fleet Monitor (`/fleet`)
- Real-time map with all active buses
- Bus list with status indicators
- Live location updates
- Speed and route information

### Analytics (`/analytics`)
- Average delay by time of day (line chart)
- Route performance comparison (bar chart)
- On-time percentage analysis
- Key insights and recommendations

## Authentication

The dashboard uses JWT authentication:

1. User logs in with credentials
2. Backend returns JWT token
3. Token stored in localStorage
4. Token sent with each API request in Authorization header
5. Token validated by backend
6. Invalid/expired tokens redirect to login

## API Integration

All API calls include the JWT token:

```javascript
headers: {
  'Authorization': `Bearer ${token}`
}
```

## Security

- JWT token authentication
- Token expiration handling
- Automatic logout on 401 errors
- Secure password handling
- HTTPS recommended for production

## Deployment

### Deploy with Nginx

```nginx
server {
    listen 80;
    server_name admin.bustracking.gov.in;

    root /var/www/bus-admin/build;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Authorization $http_authorization;
    }
}
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+

## Troubleshooting

### Login Fails

- Check backend server is running
- Verify API URL in `.env`
- Check browser console for errors
- Ensure CORS is enabled in backend

### Map Not Loading

- Verify Leaflet CSS is included
- Check browser console for errors
- Ensure API returns valid coordinates

### Real-Time Updates Not Working

- Check WebSocket URL in `.env`
- Verify WebSocket endpoint in backend
- Check firewall allows WebSocket connections

## License

Government Use
