import axios from 'axios';
import config from '../config';

const api = axios.create({
  baseURL: config.apiBaseUrl,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export const getRoutes = async () => {
  const response = await api.get('/api/v1/routes');
  return response.data;
};

export const getRouteDetail = async (routeId) => {
  const response = await api.get(`/api/v1/routes/${routeId}`);
  return response.data;
};

export const getActiveBusesOnRoute = async (routeId) => {
  const response = await api.get(`/api/v1/routes/${routeId}/buses`);
  return response.data;
};

export const getStopETA = async (stopId) => {
  const response = await api.get(`/api/v1/stops/${stopId}/eta`);
  return response.data;
};

export const getBusLocation = async (busId) => {
  const response = await api.get(`/api/v1/buses/${busId}/location`);
  return response.data;
};

export default api;
