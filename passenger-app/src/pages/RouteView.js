import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  IconButton,
  Typography,
  Paper,
  Chip,
  CircularProgress,
  Alert,
} from '@mui/material';
import { ArrowBack, Refresh } from '@mui/icons-material';
import BusMap from '../components/BusMap';
import { getRouteDetail, getActiveBusesOnRoute } from '../api/api';
import config from '../config';

const RouteView = () => {
  const { routeId } = useParams();
  const navigate = useNavigate();
  const [route, setRoute] = useState(null);
  const [buses, setBuses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadRouteData();
    const interval = setInterval(loadBuses, config.refreshInterval);
    return () => clearInterval(interval);
  }, [routeId]);

  const loadRouteData = async () => {
    try {
      setLoading(true);
      const routeData = await getRouteDetail(routeId);
      setRoute(routeData);
      await loadBuses();
      setError(null);
    } catch (err) {
      console.error('Error loading route:', err);
      setError('Failed to load route data');
    } finally {
      setLoading(false);
    }
  };

  const loadBuses = async () => {
    try {
      const busData = await getActiveBusesOnRoute(routeId);
      setBuses(busData);
    } catch (err) {
      console.error('Error loading buses:', err);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !route) {
    return (
      <Box sx={{ p: 2 }}>
        <Alert severity="error">{error || 'Route not found'}</Alert>
      </Box>
    );
  }

  const mapCenter = buses.length > 0
    ? [buses[0].latitude, buses[0].longitude]
    : route.stops.length > 0
    ? [route.stops[0].latitude, route.stops[0].longitude]
    : config.defaultMapCenter;

  return (
    <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <AppBar position="static">
        <Toolbar>
          <IconButton edge="start" color="inherit" onClick={() => navigate('/')}>
            <ArrowBack />
          </IconButton>
          <Box sx={{ flexGrow: 1, ml: 2 }}>
            <Typography variant="h6">Route {route.route_number}</Typography>
            <Typography variant="caption">{route.route_name}</Typography>
          </Box>
          <IconButton color="inherit" onClick={loadRouteData}>
            <Refresh />
          </IconButton>
        </Toolbar>
      </AppBar>

      <Box sx={{ flex: 1, position: 'relative' }}>
        <BusMap
          buses={buses}
          stops={route.stops}
          center={mapCenter}
        />
        
        <Paper
          elevation={4}
          sx={{
            position: 'absolute',
            bottom: 16,
            left: '50%',
            transform: 'translateX(-50%)',
            p: 2,
            minWidth: 200,
            maxWidth: '90%',
            zIndex: 1000,
          }}
        >
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Active Buses
          </Typography>
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
            {buses.length === 0 ? (
              <Typography variant="caption" color="text.secondary">
                No active buses on this route
              </Typography>
            ) : (
              buses.map((bus) => (
                <Chip
                  key={bus.bus_id}
                  label={bus.registration_number}
                  color="primary"
                  size="small"
                />
              ))
            )}
          </Box>
        </Paper>
      </Box>
    </Box>
  );
};

export default RouteView;
