import json
import logging
from typing import List, Dict
from fastapi import WebSocket

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSocketManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {
            "passenger": [],
            "admin": []
        }
    
    async def connect(self, websocket: WebSocket, client_type: str = "passenger"):
        await websocket.accept()
        if client_type in self.active_connections:
            self.active_connections[client_type].append(websocket)
            logger.info(f"WebSocket connected: {client_type}. Total: {len(self.active_connections[client_type])}")
    
    def disconnect(self, websocket: WebSocket, client_type: str = "passenger"):
        if client_type in self.active_connections and websocket in self.active_connections[client_type]:
            self.active_connections[client_type].remove(websocket)
            logger.info(f"WebSocket disconnected: {client_type}. Total: {len(self.active_connections[client_type])}")
    
    async def broadcast(self, message: dict, client_type: str = "passenger"):
        """Broadcast message to all connected clients of a type."""
        disconnected = []
        for connection in self.active_connections.get(client_type, []):
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to {client_type}: {e}")
                disconnected.append(connection)
        
        for conn in disconnected:
            self.disconnect(conn, client_type)
    
    async def send_location_update(self, bus_data: dict):
        """Send bus location update to all passenger and admin clients."""
        message = {
            "type": "location_update",
            "data": bus_data
        }
        await self.broadcast(message, "passenger")
        await self.broadcast(message, "admin")
    
    async def send_eta_update(self, eta_data: dict):
        """Send ETA update to passenger clients."""
        message = {
            "type": "eta_update",
            "data": eta_data
        }
        await self.broadcast(message, "passenger")
    
    async def send_bus_arrival(self, arrival_data: dict):
        """Send bus arrival notification."""
        message = {
            "type": "bus_arrival",
            "data": arrival_data
        }
        await self.broadcast(message, "passenger")
        await self.broadcast(message, "admin")
    
    async def send_admin_alert(self, alert_data: dict):
        """Send alert to admin dashboard only."""
        message = {
            "type": "admin_alert",
            "data": alert_data
        }
        await self.broadcast(message, "admin")
    
    def get_connection_count(self, client_type: str = None) -> int:
        """Get count of active connections."""
        if client_type:
            return len(self.active_connections.get(client_type, []))
        return sum(len(conns) for conns in self.active_connections.values())

ws_manager = WebSocketManager()
