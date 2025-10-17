import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  IconButton,
  Typography,
  Paper,
  List,
  ListItem,
  ListItemText,
  Chip,
  CircularProgress,
  Alert,
  Divider,
} from '@mui/material';
import { ArrowBack, Refresh, DirectionsBus, AccessTime } from '@mui/icons-material';
import { getStopETA } from '../api/api';
import { useWebSocket } from '../contexts/WebSocketContext';
import config from '../config';

const StopView = () => {
  const { stopId } = useParams();
  const navigate = useNavigate();
  const [stopData, setStopData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { etaUpdates, busArrivals } = useWebSocket();

  useEffect(() => {
    loadStopData();
    const interval = setInterval(loadStopData, config.refreshInterval);
    return () => clearInterval(interval);
  }, [stopId]);

  const loadStopData = async () => {
    try {
      setLoading(true);
      const data = await getStopETA(stopId);
      setStopData(data);
      setError(null);
    } catch (err) {
      console.error('Error loading stop data:', err);
      setError('Failed to load stop information');
    } finally {
      setLoading(false);
    }
  };

  const formatETA = (minutes) => {
    if (minutes < 1) return 'Arriving now';
    if (minutes === 1) return '1 minute';
    return `${minutes} minutes`;
  };

  const getUpdatedETA = (busId) => {
    const key = `${stopId}_${busId}`;
    return etaUpdates[key];
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !stopData) {
    return (
      <Box sx={{ p: 2 }}>
        <Alert severity="error">{error || 'Stop not found'}</Alert>
      </Box>
    );
  }

  return (
    <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <AppBar position="static">
        <Toolbar>
          <IconButton edge="start" color="inherit" onClick={() => navigate('/')}>
            <ArrowBack />
          </IconButton>
          <Box sx={{ flexGrow: 1, ml: 2 }}>
            <Typography variant="h6">{stopData.stop_name}</Typography>
            <Typography variant="caption">Stop ID: {stopData.stop_id}</Typography>
          </Box>
          <IconButton color="inherit" onClick={loadStopData}>
            <Refresh />
          </IconButton>
        </Toolbar>
      </AppBar>

      <Box sx={{ flex: 1, overflow: 'auto', p: 2 }}>
        {busArrivals.some(a => a.stop_id === stopId) && (
          <Alert severity="info" sx={{ mb: 2 }}>
            Bus arriving at this stop!
          </Alert>
        )}

        <Paper elevation={2}>
          <Box sx={{ p: 2, bgcolor: 'primary.main', color: 'white' }}>
            <Typography variant="h6">Upcoming Buses</Typography>
          </Box>
          
          {stopData.buses.length === 0 ? (
            <Box sx={{ p: 4, textAlign: 'center' }}>
              <DirectionsBus sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
              <Typography color="text.secondary">
                No buses en route to this stop
              </Typography>
            </Box>
          ) : (
            <List>
              {stopData.buses.map((bus, index) => {
                const liveETA = getUpdatedETA(bus.bus_id);
                const etaMinutes = liveETA ? liveETA.eta_minutes : bus.eta_minutes;
                const confidence = liveETA ? liveETA.confidence : bus.confidence;

                return (
                  <React.Fragment key={bus.bus_id}>
                    {index > 0 && <Divider />}
                    <ListItem>
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            <DirectionsBus color="primary" />
                            <Typography variant="h6">
                              Route {bus.route_id}
                            </Typography>
                          </Box>
                        }
                        secondary={
                          <>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 1 }}>
                              <AccessTime fontSize="small" />
                              <Typography
                                variant="h6"
                                color={etaMinutes < 5 ? 'error' : 'primary'}
                              >
                                {formatETA(etaMinutes)}
                              </Typography>
                            </Box>
                            <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
                              Distance: {bus.distance_km} km
                            </Typography>
                            <Box sx={{ mt: 1 }}>
                              <Chip
                                label={`${Math.round(confidence * 100)}% confident`}
                                size="small"
                                color={confidence > 0.8 ? 'success' : 'default'}
                              />
                            </Box>
                          </>
                        }
                      />
                    </ListItem>
                  </React.Fragment>
                );
              })}
            </List>
          )}
        </Paper>
      </Box>
    </Box>
  );
};

export default StopView;
