#!/usr/bin/env python3
"""
ETM Main Module - GPS Data Collection and Transmission
This module runs as a background service on the ETM device.
"""

import time
import logging
import signal
import sys
from datetime import datetime
from config import config
from gps_collector import GPSCollector
from data_transmitter import DataTransmitter
from queue_manager import QueueManager

logging.basicConfig(
    level=getattr(logging, config.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ETMService:
    def __init__(self, use_mock_gps: bool = False):
        self.running = False
        self.gps_collector = GPSCollector(use_mock_data=use_mock_gps)
        self.data_transmitter = DataTransmitter()
        self.queue_manager = QueueManager(max_size=config.offline_queue_max_size)
        self.current_trip_id = None
        
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)
    
    def start(self):
        """Start the ETM service."""
        try:
            config.validate_config()
            logger.info("=" * 60)
            logger.info("ETM Service Starting")
            logger.info(f"Bus ID: {config.bus_id}")
            logger.info(f"Route ID: {config.route_id}")
            logger.info(f"Update Interval: {config.gps_update_interval}s")
            logger.info("=" * 60)
            
            self.running = True
            self._main_loop()
            
        except ValueError as e:
            logger.error(f"Configuration error: {e}")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Failed to start service: {e}")
            sys.exit(1)
    
    def _main_loop(self):
        """Main service loop."""
        consecutive_failures = 0
        max_consecutive_failures = 5
        
        while self.running:
            try:
                loop_start_time = time.time()
                
                # Collect GPS data
                gps_data = self.gps_collector.get_gps_data()
                
                if gps_data and self.gps_collector.is_valid_location(gps_data):
                    # Try to send data
                    success = self.data_transmitter.send_with_retry(
                        gps_data,
                        self.current_trip_id
                    )
                    
                    if success:
                        consecutive_failures = 0
                        
                        # Process offline queue if exists
                        if self.queue_manager.get_queue_size() > 0:
                            self._process_offline_queue()
                    else:
                        consecutive_failures += 1
                        logger.warning(f"Consecutive failures: {consecutive_failures}")
                        
                        # Add to offline queue
                        self.queue_manager.enqueue(gps_data, self.current_trip_id)
                        logger.info(f"Data queued. Queue size: {self.queue_manager.get_queue_size()}")
                        
                        # Check if too many failures
                        if consecutive_failures >= max_consecutive_failures:
                            logger.error("Too many consecutive failures. Network might be down.")
                            # Optionally: Enter low-power mode or increase interval
                else:
                    logger.warning("Invalid or no GPS data available")
                
                # Calculate sleep time to maintain interval
                elapsed_time = time.time() - loop_start_time
                sleep_time = max(0, config.gps_update_interval - elapsed_time)
                
                if sleep_time > 0:
                    time.sleep(sleep_time)
                
            except Exception as e:
                logger.error(f"Error in main loop: {e}", exc_info=True)
                time.sleep(config.gps_update_interval)
    
    def _process_offline_queue(self):
        """Process offline queue when connection is restored."""
        logger.info(f"Processing offline queue ({self.queue_manager.get_queue_size()} items)")
        
        batch_size = 10
        items = self.queue_manager.dequeue(batch_size)
        successful_ids = []
        
        for item in items:
            success = self.data_transmitter.send_location_data(
                item["gps_data"],
                item.get("trip_id")
            )
            
            if success:
                successful_ids.append(item["id"])
            else:
                logger.warning("Failed to send queued item. Stopping queue processing.")
                break
        
        if successful_ids:
            self.queue_manager.remove_items(successful_ids)
            logger.info(f"Processed {len(successful_ids)} queued items")
    
    def set_trip_id(self, trip_id: str):
        """Set current trip ID (can be called by ticketing software)."""
        self.current_trip_id = trip_id
        logger.info(f"Trip ID updated: {trip_id}")
    
    def shutdown(self, signum, frame):
        """Graceful shutdown."""
        logger.info("Shutdown signal received. Stopping service...")
        self.running = False
        
        queue_size = self.queue_manager.get_queue_size()
        if queue_size > 0:
            logger.info(f"Warning: {queue_size} items remain in offline queue")
        
        sys.exit(0)

def main():
    """Entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='ETM GPS Tracking Service')
    parser.add_argument(
        '--mock-gps',
        action='store_true',
        help='Use mock GPS data for testing'
    )
    parser.add_argument(
        '--trip-id',
        type=str,
        help='Set trip ID for this run'
    )
    
    args = parser.parse_args()
    
    service = ETMService(use_mock_gps=args.mock_gps)
    
    if args.trip_id:
        service.set_trip_id(args.trip_id)
    
    service.start()

if __name__ == "__main__":
    main()
