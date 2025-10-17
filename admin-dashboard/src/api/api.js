import axios from 'axios';
import config from '../config';

const api = axios.create({
  baseURL: config.apiBaseUrl,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('admin_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('admin_token');
      window.location.href = '/login';
    }
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export const login = async (username, password) => {
  const formData = new FormData();
  formData.append('username', username);
  formData.append('password', password);
  const response = await axios.post(`${config.apiBaseUrl}/api/v1/auth/login`, formData);
  return response.data;
};

export const getFleetStatus = async () => {
  const response = await api.get('/api/v1/admin/fleet/status');
  return response.data;
};

export const getAllBuses = async () => {
  const response = await api.get('/api/v1/admin/buses');
  return response.data;
};

export const getRoutes = async () => {
  const response = await api.get('/api/v1/routes');
  return response.data;
};

export default api;
