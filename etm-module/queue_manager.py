import json
import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QueueManager:
    """
    Local SQLite queue for storing GPS data when offline.
    Ensures data is not lost during network failures.
    """
    
    def __init__(self, db_path: str = "offline_queue.db", max_size: int = 1000):
        self.db_path = db_path
        self.max_size = max_size
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database for offline queue."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gps_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info(f"Queue database initialized: {self.db_path}")
    
    def enqueue(self, gps_data: Dict, trip_id: Optional[str] = None) -> bool:
        """
        Add GPS data to offline queue.
        """
        try:
            if self.get_queue_size() >= self.max_size:
                logger.warning(f"Queue is full ({self.max_size} items). Removing oldest entry.")
                self._remove_oldest()
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            queue_item = {
                "gps_data": gps_data,
                "trip_id": trip_id
            }
            
            cursor.execute(
                'INSERT INTO gps_queue (timestamp, data) VALUES (?, ?)',
                (datetime.utcnow().isoformat(), json.dumps(queue_item))
            )
            
            conn.commit()
            conn.close()
            logger.debug(f"Item added to queue. Queue size: {self.get_queue_size()}")
            return True
            
        except Exception as e:
            logger.error(f"Error enqueueing data: {e}")
            return False
    
    def dequeue(self, batch_size: int = 10) -> List[Dict]:
        """
        Retrieve and remove items from queue.
        Returns list of queue items with their IDs.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT id, data FROM gps_queue ORDER BY id ASC LIMIT ?',
                (batch_size,)
            )
            
            rows = cursor.fetchall()
            items = []
            
            for row in rows:
                item_id, data_json = row
                data = json.loads(data_json)
                items.append({
                    "id": item_id,
                    "gps_data": data["gps_data"],
                    "trip_id": data.get("trip_id")
                })
            
            conn.close()
            return items
            
        except Exception as e:
            logger.error(f"Error dequeuing data: {e}")
            return []
    
    def remove_items(self, item_ids: List[int]) -> bool:
        """
        Remove specific items from queue after successful transmission.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            placeholders = ','.join('?' * len(item_ids))
            cursor.execute(
                f'DELETE FROM gps_queue WHERE id IN ({placeholders})',
                item_ids
            )
            
            conn.commit()
            conn.close()
            logger.info(f"Removed {len(item_ids)} items from queue")
            return True
            
        except Exception as e:
            logger.error(f"Error removing items from queue: {e}")
            return False
    
    def get_queue_size(self) -> int:
        """Get current queue size."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM gps_queue')
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception as e:
            logger.error(f"Error getting queue size: {e}")
            return 0
    
    def _remove_oldest(self):
        """Remove oldest item when queue is full."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM gps_queue WHERE id = (SELECT MIN(id) FROM gps_queue)')
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error removing oldest item: {e}")
    
    def clear_queue(self):
        """Clear entire queue (use with caution)."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM gps_queue')
            conn.commit()
            conn.close()
            logger.info("Queue cleared")
        except Exception as e:
            logger.error(f"Error clearing queue: {e}")
