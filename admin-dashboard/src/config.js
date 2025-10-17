const config = {
  apiBaseUrl: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000',
  wsUrl: process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws/admin',
  defaultMapCenter: [12.9716, 77.5946],
  defaultMapZoom: 12,
  refreshInterval: 30000,
};

export default config;
