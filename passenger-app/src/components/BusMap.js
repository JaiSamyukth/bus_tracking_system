import React, { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import { useWebSocket } from '../contexts/WebSocketContext';
import config from '../config';

import 'leaflet/dist/leaflet.css';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const busIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,' + btoa(`
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#1976d2" width="40" height="40">
      <path d="M12 2c-4 0-8 .5-8 4v10c0 1.5 1.5 2 3 2h2c0 1.66 1.34 3 3 3s3-1.34 3-3h2c1.5 0 3-.5 3-2V6c0-3.5-4-4-8-4zm0 2c3.71 0 5.91.46 6 2H6c.09-1.54 2.29-2 6-2zM7.5 17c-.83 0-1.5-.67-1.5-1.5S6.67 14 7.5 14s1.5.67 1.5 1.5S8.33 17 7.5 17zm9 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zm2.5-5H5V7h14v5z"/>
    </svg>
  `),
  iconSize: [40, 40],
  iconAnchor: [20, 40],
  popupAnchor: [0, -40],
});

const stopIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,' + btoa(`
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#dc004e" width="30" height="30">
      <circle cx="12" cy="12" r="8" fill="#dc004e"/>
      <circle cx="12" cy="12" r="3" fill="white"/>
    </svg>
  `),
  iconSize: [30, 30],
  iconAnchor: [15, 15],
  popupAnchor: [0, -15],
});

function MapController({ center, zoom }) {
  const map = useMap();
  
  useEffect(() => {
    if (center) {
      map.setView(center, zoom || 13);
    }
  }, [center, zoom, map]);
  
  return null;
}

const BusMap = ({ buses = [], stops = [], routePath = null, center = null }) => {
  const { locationUpdates } = useWebSocket();
  const [mapCenter] = useState(center || config.defaultMapCenter);

  const updatedBuses = buses.map(bus => {
    const liveLocation = locationUpdates[bus.bus_id];
    if (liveLocation) {
      return {
        ...bus,
        latitude: liveLocation.latitude,
        longitude: liveLocation.longitude,
        speed: liveLocation.speed,
        heading: liveLocation.heading,
      };
    }
    return bus;
  });

  return (
    <MapContainer
      center={mapCenter}
      zoom={config.defaultMapZoom}
      style={{ height: '100%', width: '100%' }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      
      <MapController center={center} />

      {updatedBuses.map((bus) => (
        <Marker
          key={bus.bus_id}
          position={[bus.latitude, bus.longitude]}
          icon={busIcon}
        >
          <Popup>
            <div>
              <strong>{bus.bus_id}</strong><br />
              Registration: {bus.registration_number}<br />
              {bus.speed && `Speed: ${Math.round(bus.speed)} km/h`}<br />
              Last updated: {new Date(bus.last_updated).toLocaleTimeString()}
            </div>
          </Popup>
        </Marker>
      ))}

      {stops.map((stop) => (
        <Marker
          key={stop.stop_id}
          position={[stop.latitude, stop.longitude]}
          icon={stopIcon}
        >
          <Popup>
            <div>
              <strong>{stop.stop_name}</strong><br />
              {stop.stop_sequence && `Stop #${stop.stop_sequence}`}
            </div>
          </Popup>
        </Marker>
      ))}

      {routePath && (
        <Polyline
          positions={routePath}
          color="#1976d2"
          weight={4}
          opacity={0.6}
        />
      )}
    </MapContainer>
  );
};

export default BusMap;
