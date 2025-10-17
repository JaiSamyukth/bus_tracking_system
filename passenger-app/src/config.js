const config = {
  apiBaseUrl: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000',
  wsUrl: process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws/passenger',
  defaultMapCenter: [12.9716, 77.5946],
  defaultMapZoom: 13,
  refreshInterval: 15000,
};

export default config;
