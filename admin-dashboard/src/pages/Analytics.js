import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Container,
  Paper,
  Grid,
} from '@mui/material';
import { ArrowBack } from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LineChart,
  Line,
} from 'recharts';

const Analytics = () => {
  const navigate = useNavigate();

  const delayData = [
    { hour: '6-8 AM', avgDelay: 3 },
    { hour: '8-10 AM', avgDelay: 8 },
    { hour: '10-12 PM', avgDelay: 5 },
    { hour: '12-2 PM', avgDelay: 6 },
    { hour: '2-4 PM', avgDelay: 4 },
    { hour: '4-6 PM', avgDelay: 10 },
    { hour: '6-8 PM', avgDelay: 9 },
    { hour: '8-10 PM', avgDelay: 4 },
  ];

  const routePerformance = [
    { route: 'RT-500K', onTime: 85, delayed: 15 },
    { route: 'RT-201', onTime: 78, delayed: 22 },
    { route: 'RT-305', onTime: 92, delayed: 8 },
    { route: 'RT-410', onTime: 80, delayed: 20 },
  ];

  return (
    <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <AppBar position="static">
        <Toolbar>
          <IconButton edge="start" color="inherit" onClick={() => navigate('/')}>
            <ArrowBack />
          </IconButton>
          <Typography variant="h6" sx={{ ml: 2 }}>
            Analytics & Reports
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ flex: 1, py: 4, overflow: 'auto' }}>
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Average Delay by Time of Day
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={delayData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="hour" />
                  <YAxis label={{ value: 'Delay (minutes)', angle: -90, position: 'insideLeft' }} />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="avgDelay" stroke="#1976d2" name="Avg Delay" />
                </LineChart>
              </ResponsiveContainer>
            </Paper>
          </Grid>

          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Route Performance (On-Time %)
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={routePerformance}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="route" />
                  <YAxis label={{ value: 'Percentage', angle: -90, position: 'insideLeft' }} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="onTime" fill="#4caf50" name="On Time %" />
                  <Bar dataKey="delayed" fill="#ff9800" name="Delayed %" />
                </BarChart>
              </ResponsiveContainer>
            </Paper>
          </Grid>

          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Key Insights
              </Typography>
              <Typography variant="body1" paragraph>
                • Peak delay times: 4-6 PM (10 min avg) and 8-10 AM (8 min avg)
              </Typography>
              <Typography variant="body1" paragraph>
                • Best performing route: RT-305 (92% on-time)
              </Typography>
              <Typography variant="body1" paragraph>
                • Route requiring attention: RT-201 (22% delayed)
              </Typography>
              <Typography variant="body1">
                • Overall fleet on-time performance: 84%
              </Typography>
            </Paper>
          </Grid>
        </Grid>
      </Container>
    </Box>
  );
};

export default Analytics;
