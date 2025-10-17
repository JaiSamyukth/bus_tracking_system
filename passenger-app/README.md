# Passenger App - Bus Tracking System

Progressive Web App (PWA) for passengers to track buses in real-time.

## Features

- Real-time bus tracking on interactive map
- ETA calculation for buses at stops
- Route search and filtering
- WebSocket-based live updates
- Offline capability (PWA)
- Responsive design (mobile-first)
- Low-bandwidth optimized

## Technology Stack

- React 18
- Material-UI (MUI)
- React Leaflet (maps)
- Socket.IO (WebSocket)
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
REACT_APP_WS_URL=ws://localhost:8000/ws/passenger
```

For production, use your actual API URL:
```
REACT_APP_API_BASE_URL=https://api.bustracking.gov.in
REACT_APP_WS_URL=wss://api.bustracking.gov.in/ws/passenger
```

## Development

```bash
npm start
```

App will open at `http://localhost:3000`

## Build for Production

```bash
npm run build
```

This creates an optimized production build in the `build/` folder.

## Deployment

### Deploy to Static Hosting (Netlify, Vercel, etc.)

```bash
npm run build
# Upload the 'build' folder
```

### Deploy with Nginx

```nginx
server {
    listen 80;
    server_name bustracking.gov.in;

    root /var/www/bus-tracker/build;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
    }

    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### PWA Installation

The app can be installed on mobile devices:
1. Open in mobile browser
2. Look for "Add to Home Screen" prompt
3. Install as standalone app

## Pages

### Home (`/`)
- List all routes
- Search routes by number, name, or location
- Navigate to route details

### Route View (`/route/:routeId`)
- Interactive map with route path
- Real-time bus locations on route
- All stops along the route
- Active bus indicators

### Stop View (`/stop/:stopId`)
- List of buses arriving at stop
- ETA for each bus
- Confidence indicator
- Real-time updates

### Favorites (`/favorites`)
- Saved favorite routes
- Quick access to frequently used routes

## Real-Time Features

### WebSocket Connection

The app maintains a WebSocket connection to receive:
- Bus location updates (every 5-15 seconds)
- ETA recalculations
- Bus arrival notifications

### Auto-Reconnection

If WebSocket disconnects, it automatically reconnects after 5 seconds.

## Offline Support

- Service Worker caches app shell
- Works offline after first visit
- Displays cached route information
- Syncs when connection restored

## Performance

- Lazy loading of components
- Image optimization
- Code splitting
- Minified production build
- Gzip compression
- CDN-ready

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari 14+, Chrome Mobile)

## Testing

```bash
npm test
```

## Troubleshooting

### Map not displaying

Check that Leaflet CSS is loaded:
```html
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
```

### WebSocket connection failing

- Verify backend server is running
- Check `REACT_APP_WS_URL` in `.env`
- Ensure firewall allows WebSocket connections

### API calls failing

- Verify backend URL in `.env`
- Check CORS settings in backend
- Open browser DevTools → Network tab for errors

## License

Government Use
