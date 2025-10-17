import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Container,
  Grid,
  Paper,
  Card,
  CardContent,
  Button,
  Menu,
  MenuItem,
} from '@mui/material';
import {
  Menu as MenuIcon,
  DirectionsBus,
  Schedule,
  Warning,
  Refresh,
  Logout,
  Assessment,
  Map,
} from '@mui/icons-material';
import { getFleetStatus } from '../api/api';

const Dashboard = ({ setIsAuthenticated }) => {
  const navigate = useNavigate();
  const [fleetStatus, setFleetStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [anchorEl, setAnchorEl] = useState(null);

  useEffect(() => {
    loadFleetStatus();
    const interval = setInterval(loadFleetStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const loadFleetStatus = async () => {
    try {
      const data = await getFleetStatus();
      setFleetStatus(data);
    } catch (err) {
      console.error('Error loading fleet status:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('admin_token');
    setIsAuthenticated(false);
    navigate('/login');
  };

  const handleMenuOpen = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  return (
    <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <AppBar position="static">
        <Toolbar>
          <IconButton edge="start" color="inherit" onClick={handleMenuOpen}>
            <MenuIcon />
          </IconButton>
          <Typography variant="h6" sx={{ flexGrow: 1, ml: 2 }}>
            Admin Dashboard
          </Typography>
          <IconButton color="inherit" onClick={loadFleetStatus}>
            <Refresh />
          </IconButton>
          <IconButton color="inherit" onClick={handleLogout}>
            <Logout />
          </IconButton>
        </Toolbar>
      </AppBar>

      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleMenuClose}
      >
        <MenuItem onClick={() => { navigate('/'); handleMenuClose(); }}>
          <Assessment sx={{ mr: 1 }} /> Dashboard
        </MenuItem>
        <MenuItem onClick={() => { navigate('/fleet'); handleMenuClose(); }}>
          <Map sx={{ mr: 1 }} /> Fleet Monitor
        </MenuItem>
        <MenuItem onClick={() => { navigate('/analytics'); handleMenuClose(); }}>
          <Assessment sx={{ mr: 1 }} /> Analytics
        </MenuItem>
      </Menu>

      <Container maxWidth="lg" sx={{ flex: 1, py: 4, overflow: 'auto' }}>
        <Typography variant="h4" gutterBottom>
          Fleet Overview
        </Typography>

        {fleetStatus && (
          <Grid container spacing={3}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <DirectionsBus color="primary" sx={{ mr: 1 }} />
                    <Typography color="text.secondary" variant="body2">
                      Total Buses
                    </Typography>
                  </Box>
                  <Typography variant="h3">{fleetStatus.total_buses}</Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <DirectionsBus color="success" sx={{ mr: 1 }} />
                    <Typography color="text.secondary" variant="body2">
                      Active Buses
                    </Typography>
                  </Box>
                  <Typography variant="h3" color="success.main">
                    {fleetStatus.active_buses}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Schedule color="primary" sx={{ mr: 1 }} />
                    <Typography color="text.secondary" variant="body2">
                      On-Time %
                    </Typography>
                  </Box>
                  <Typography variant="h3" color={fleetStatus.on_time_percentage >= 80 ? 'success.main' : 'warning.main'}>
                    {fleetStatus.on_time_percentage}%
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Warning color="warning" sx={{ mr: 1 }} />
                    <Typography color="text.secondary" variant="body2">
                      Avg Delay
                    </Typography>
                  </Box>
                  <Typography variant="h3" color="warning.main">
                    {fleetStatus.avg_delay_minutes} min
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12}>
              <Paper sx={{ p: 3 }}>
                <Typography variant="h6" gutterBottom>
                  Quick Actions
                </Typography>
                <Grid container spacing={2}>
                  <Grid item>
                    <Button
                      variant="contained"
                      startIcon={<Map />}
                      onClick={() => navigate('/fleet')}
                    >
                      Fleet Monitor
                    </Button>
                  </Grid>
                  <Grid item>
                    <Button
                      variant="contained"
                      startIcon={<Assessment />}
                      onClick={() => navigate('/analytics')}
                    >
                      View Analytics
                    </Button>
                  </Grid>
                </Grid>
              </Paper>
            </Grid>
          </Grid>
        )}
      </Container>
    </Box>
  );
};

export default Dashboard;
