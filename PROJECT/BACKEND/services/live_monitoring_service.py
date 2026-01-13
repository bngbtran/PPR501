import asyncio
import logging
from datetime import datetime
from typing import Dict

from app.database import SessionLocal
from app import crud, schemas

logger = logging.getLogger(__name__)

class LiveMonitoringService:
    """
    Service to monitor live streams and save traffic stats to database
    """

    def __init__(self, yolo_worker=None):
        """
        Initialize monitoring service
        Args:
            yolo_worker: Reference to YOLOBackgroundWorker instance (shared)
        """
        self.yolo_worker = yolo_worker
        self.is_running = False
        self.current_streams: Dict[str, bool] = {}

    async def monitor_stream(
        self, intersection_id: str, youtube_url: str, interval_minutes: int = 5
    ):
        """
        Monitor a single stream by periodically reading stats from YOLO worker cache
        and saving to database
        """
        logger.info(f"[{intersection_id}] Stream monitoring task started")
        logger.info(f"[{intersection_id}] YouTube URL: {youtube_url}")
        logger.info(f"[{intersection_id}] Interval: {interval_minutes} minutes")
        self.current_streams[intersection_id] = True

        # Wait for worker to initialize
        await asyncio.sleep(5)

        while self.is_running and self.current_streams.get(intersection_id, False):
            try:
                if not self.yolo_worker:
                    logger.error(f"[{intersection_id}] YOLO worker not available")
                    await asyncio.sleep(60)
                    continue

                # Read latest stats from worker cache
                stats = self.yolo_worker.get_latest_stats(intersection_id)
                
                if not stats:
                    logger.warning(f"[{intersection_id}] No stats available from worker yet")
                    await asyncio.sleep(30)
                    continue

                # Save to database
                db = SessionLocal()
                try:
                    traffic_data = schemas.TrafficDensityCreate(
                        intersection_id=stats["intersection_id"],
                        density_value=stats["density"],
                        vehicle_count=stats["vehicle_count"],
                        congestion_status=stats["congestion_status"],
                        timestamp=datetime.utcnow(),
                    )

                    crud.create_traffic_density(db, traffic_data)
                    
                    logger.info(
                        f"[{intersection_id}] Saved to DB: "
                        f"Vehicles={stats['vehicle_count']}, "
                        f"Density={stats['density']:.4f}, "
                        f"Status={stats['congestion_status']}"
                    )
                    
                except Exception as e:
                    logger.error(f"[{intersection_id}] Could not save to DB: {e}")
                finally:
                    db.close()

                # Wait for next cycle
                logger.info(f"[{intersection_id}] Waiting {interval_minutes} minutes for next cycle...")
                await asyncio.sleep(interval_minutes * 60)

            except Exception as e:
                logger.error(f"[{intersection_id}] Error in monitoring loop: {e}")
                await asyncio.sleep(60)

        logger.info(f"Stopped monitoring for {intersection_id}")
        self.current_streams.pop(intersection_id, None)

    async def start_monitoring(self, streams_config: list):
        """
        Start monitoring all streams
        """
        self.is_running = True

        # Create tasks for each stream
        tasks = []
        logger.info(f"Initializing monitoring for {len(streams_config)} streams...")
        
        for i, config in enumerate(streams_config, 1):
            logger.info(f"  Stream {i}: ID={config.get('intersection_id')}, Enabled={config.get('enabled', True)}")
            
            if config.get("enabled", True):
                logger.info(f"  Creating task for {config['intersection_id']}...")
                task = asyncio.create_task(
                    self.monitor_stream(
                        intersection_id=config["intersection_id"],
                        youtube_url=config["youtube_url"],
                        interval_minutes=config.get("interval_minutes", 5),
                    )
                )
                tasks.append(task)

        logger.info(f"Started monitoring {len(tasks)} streams")
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def stop_monitoring(self):
        """
        Stop monitoring
        """
        logger.info("Stopping all monitoring...")
        self.is_running = False

        # Wait for all streams to stop
        for intersection_id in list(self.current_streams.keys()):
            self.current_streams[intersection_id] = False

        await asyncio.sleep(2)
        logger.info("All monitoring stopped")

    def stop_stream(self, intersection_id: str):
        """
        Stop monitoring a specific stream
        """
        if intersection_id in self.current_streams:
            self.current_streams[intersection_id] = False
            logger.info(f"Stopping monitoring for {intersection_id}")
