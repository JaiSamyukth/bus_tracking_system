import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Paper,
  List,
  ListItem,
  ListItemText,
  Chip,
  Divider,
} from '@mui/material';
import { ArrowBack, Refresh } from '@mui/icons-material';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';
import { getAllBuses } from '../api/api';
import config from '../config';

const busIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,' + btoa(`
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#1976d2" width="40" height="40">
      <path d="M12 2c-4 0-8 .5-8 4v10c0 1.5 1.5 2 3 2h2c0 1.66 1.34 3 3 3s3-1.34 3-3h2c1.5 0 3-.5 3-2V6c0-3.5-4-4-8-4zm0 2c3.71 0 5.91.46 6 2H6c.09-1.54 2.29-2 6-2zM7.5 17c-.83 0-1.5-.67-1.5-1.5S6.67 14 7.5 14s1.5.67 1.5 1.5S8.33 17 7.5 17zm9 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zm2.5-5H5V7h14v5z"/>
    </svg>
  `),
  iconSize: [40, 40],
  iconAnchor: [20, 40],
  popupAnchor: [0, -40],
});

const FleetMonitor = () => {
  const navigate = useNavigate();
  const [buses, setBuses] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadBuses();
    const interval = setInterval(loadBuses, 15000);
    return () => clearInterval(interval);
  }, []);

  const loadBuses = async () => {
    try {
      const data = await getAllBuses();
      setBuses(data);
    } catch (err) {
      console.error('Error loading buses:', err);
    } finally {
      setLoading(false);
    }
  };

  const activeBuses = buses.filter(b => b.latitude && b.longitude);

  return (
    <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <AppBar position="static">
        <Toolbar>
          <IconButton edge="start" color="inherit" onClick={() => navigate('/')}>
            <ArrowBack />
          </IconButton>
          <Typography variant="h6" sx={{ flexGrow: 1, ml: 2 }}>
            Fleet Monitor
          </Typography>
          <IconButton color="inherit" onClick={loadBuses}>
            <Refresh />
          </IconButton>
        </Toolbar>
      </AppBar>

      <Box sx={{ flex: 1, display: 'flex' }}>
        <Box sx={{ flex: 1 }}>
          <MapContainer
            center={config.defaultMapCenter}
            zoom={config.defaultMapZoom}
            style={{ height: '100%', width: '100%' }}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {activeBuses.map((bus) => (
              <Marker
                key={bus.bus_id}
                position={[bus.latitude, bus.longitude]}
                icon={busIcon}
              >
                <Popup>
                  <div>
                    <strong>{bus.bus_id}</strong><br />
                    Reg: {bus.registration_number}<br />
                    {bus.route_number && `Route: ${bus.route_number}`}<br />
                    {bus.speed && `Speed: ${Math.round(bus.speed)} km/h`}<br />
                    Status: <Chip label={bus.status} size="small" color={bus.status === 'active' ? 'success' : 'default'} />
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </Box>

        <Paper sx={{ width: 350, overflow: 'auto' }}>
          <Box sx={{ p: 2, bgcolor: 'primary.main', color: 'white' }}>
            <Typography variant="h6">Active Buses ({activeBuses.length})</Typography>
          </Box>
          <List>
            {activeBuses.map((bus, index) => (
              <React.Fragment key={bus.bus_id}>
                {index > 0 && <Divider />}
                <ListItem>
                  <ListItemText
                    primary={bus.registration_number}
                    secondary={
                      <>
                        {bus.route_number && `Route: ${bus.route_number}`}<br />
                        {bus.speed && `Speed: ${Math.round(bus.speed)} km/h`}<br />
                        <Chip
                          label={bus.status}
                          size="small"
                          color={bus.status === 'active' ? 'success' : 'default'}
                          sx={{ mt: 0.5 }}
                        />
                      </>
                    }
                  />
                </ListItem>
              </React.Fragment>
            ))}
          </List>
        </Paper>
      </Box>
    </Box>
  );
};

export default FleetMonitor;
