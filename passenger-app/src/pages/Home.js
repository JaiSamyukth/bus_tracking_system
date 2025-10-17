import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  TextField,
  List,
  ListItem,
  ListItemText,
  Typography,
  AppBar,
  Toolbar,
  IconButton,
  Box,
  CircularProgress,
  Alert,
} from '@mui/material';
import { Search, Star, Directions } from '@mui/icons-material';
import { getRoutes } from '../api/api';

const Home = () => {
  const navigate = useNavigate();
  const [routes, setRoutes] = useState([]);
  const [filteredRoutes, setFilteredRoutes] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadRoutes();
  }, []);

  const loadRoutes = async () => {
    try {
      setLoading(true);
      const data = await getRoutes();
      setRoutes(data);
      setFilteredRoutes(data);
      setError(null);
    } catch (err) {
      console.error('Error loading routes:', err);
      setError('Failed to load routes. Please check your connection.');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (query) => {
    setSearchQuery(query);
    const filtered = routes.filter(
      (route) =>
        route.route_number.toLowerCase().includes(query.toLowerCase()) ||
        route.route_name.toLowerCase().includes(query.toLowerCase()) ||
        route.origin.toLowerCase().includes(query.toLowerCase()) ||
        route.destination.toLowerCase().includes(query.toLowerCase())
    );
    setFilteredRoutes(filtered);
  };

  const handleRouteClick = (routeId) => {
    navigate(`/route/${routeId}`);
  };

  return (
    <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <AppBar position="static">
        <Toolbar>
          <Directions sx={{ mr: 2 }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Bus Tracker
          </Typography>
          <IconButton color="inherit" onClick={() => navigate('/favorites')}>
            <Star />
          </IconButton>
        </Toolbar>
      </AppBar>

      <Container maxWidth="md" sx={{ flex: 1, py: 2, overflow: 'auto' }}>
        <Paper elevation={2} sx={{ p: 2, mb: 2 }}>
          <TextField
            fullWidth
            placeholder="Search by route number, name, or location..."
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
            InputProps={{
              startAdornment: <Search sx={{ color: 'action.active', mr: 1 }} />,
            }}
          />
        </Paper>

        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
            <CircularProgress />
          </Box>
        )}

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {!loading && !error && (
          <Paper elevation={2}>
            {filteredRoutes.length === 0 ? (
              <Box sx={{ p: 4, textAlign: 'center' }}>
                <Typography color="text.secondary">
                  No routes found
                </Typography>
              </Box>
            ) : (
              <List>
                {filteredRoutes.map((route) => (
                  <ListItem
                    key={route.route_id}
                    button
                    onClick={() => handleRouteClick(route.route_id)}
                    divider
                  >
                    <ListItemText
                      primary={
                        <Typography variant="h6">
                          Route {route.route_number}
                        </Typography>
                      }
                      secondary={
                        <>
                          <Typography variant="body2" component="span">
                            {route.route_name}
                          </Typography>
                          <br />
                          <Typography variant="caption" color="text.secondary">
                            {route.origin} → {route.destination}
                          </Typography>
                          {route.distance_km && (
                            <>
                              <br />
                              <Typography variant="caption" color="text.secondary">
                                Distance: {route.distance_km} km
                              </Typography>
                            </>
                          )}
                        </>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            )}
          </Paper>
        )}
      </Container>
    </Box>
  );
};

export default Home;
