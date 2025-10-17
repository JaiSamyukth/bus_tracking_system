import React, { createContext, useContext, useEffect, useState, useRef } from 'react';
import { io } from 'socket.io-client';
import config from '../config';

const WebSocketContext = createContext(null);

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within WebSocketProvider');
  }
  return context;
};

export const WebSocketProvider = ({ children }) => {
  const [socket, setSocket] = useState(null);
  const [connected, setConnected] = useState(false);
  const [locationUpdates, setLocationUpdates] = useState({});
  const [etaUpdates, setETAUpdates] = useState({});
  const [busArrivals, setBusArrivals] = useState([]);
  const socketRef = useRef(null);

  useEffect(() => {
    const connectWebSocket = () => {
      const ws = new WebSocket(config.wsUrl);

      ws.onopen = () => {
        console.log('WebSocket connected');
        setConnected(true);
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          handleMessage(message);
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setConnected(false);
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setConnected(false);
        
        setTimeout(connectWebSocket, 5000);
      };

      socketRef.current = ws;
      setSocket(ws);
    };

    connectWebSocket();

    return () => {
      if (socketRef.current) {
        socketRef.current.close();
      }
    };
  }, []);

  const handleMessage = (message) => {
    switch (message.type) {
      case 'location_update':
        setLocationUpdates(prev => ({
          ...prev,
          [message.data.bus_id]: message.data
        }));
        break;
      
      case 'eta_update':
        const key = `${message.data.stop_id}_${message.data.bus_id}`;
        setETAUpdates(prev => ({
          ...prev,
          [key]: message.data
        }));
        break;
      
      case 'bus_arrival':
        setBusArrivals(prev => [...prev, message.data]);
        setTimeout(() => {
          setBusArrivals(prev => prev.filter(a => a.timestamp !== message.data.timestamp));
        }, 30000);
        break;
      
      default:
        console.log('Unknown message type:', message.type);
    }
  };

  const value = {
    socket,
    connected,
    locationUpdates,
    etaUpdates,
    busArrivals,
  };

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  );
};
