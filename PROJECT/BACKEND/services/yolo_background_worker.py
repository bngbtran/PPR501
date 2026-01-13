import os
import sys
import warnings
import threading
import time
import cv2
import logging
import math
from typing import Dict, Optional
from datetime import datetime
import yt_dlp

from services.yolo_detection_service import YOLODetectionService

# Suppress warnings
os.environ['OPENCV_FFMPEG_LOGLEVEL'] = '-8'
os.environ['OPENCV_LOG_LEVEL'] = 'SILENT'
os.environ['OPENCV_VIDEOIO_DEBUG'] = '0'
warnings.filterwarnings('ignore')
cv2.setLogLevel(0)

logger = logging.getLogger(__name__)


class SuppressFFmpegOutput:
    """Context manager to suppress FFmpeg stderr output"""
    def __enter__(self):
        self._original_stderr = sys.stderr
        sys.stderr = open(os.devnull, 'w')
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stderr.close()
        sys.stderr = self._original_stderr


class YOLOBackgroundWorker:
    """
    Background worker chạy YOLO detection cho từng camera
    Chỉ chạy 1 lần cho mỗi camera, không phụ thuộc số client
    """
    
    def __init__(self, yolo_model: str = "yolov8n.pt"):
        """Initialize worker với YOLO model"""
        self.yolo_service = YOLODetectionService(model_name=yolo_model)
        
        # Cache cho frames và stats (thread-safe)
        self._lock = threading.Lock()
        self.latest_frames: Dict[str, bytes] = {}
        self.latest_stats: Dict[str, dict] = {}
        
        # Worker threads
        self._workers: Dict[str, threading.Thread] = {}
        self._stop_flags: Dict[str, threading.Event] = {}
        
        # Stream URL cache
        self._stream_urls: Dict[str, str] = {}
        self._url_timestamps: Dict[str, float] = {}
        
        logger.info("YOLO Background Worker initialized")
    
    def get_youtube_stream_url(self, youtube_url: str, camera_id: str) -> Optional[str]:
        """
        Get direct stream URL from YouTube with caching
        URL expires sau ~6 giờ, refresh khi cần
        """
        current_time = time.time()
        
        # Check cache (refresh sau 5 giờ)
        if camera_id in self._stream_urls:
            age = current_time - self._url_timestamps.get(camera_id, 0)
            if age < 18000:  # 5 hours
                return self._stream_urls[camera_id]
        
        try:
            ydl_opts = {
                "format": "best[ext=mp4]/best",
                "quiet": True,
                "no_warnings": True,
                "socket_timeout": 30,
                "retries": 3,
            }
            
            with SuppressFFmpegOutput():
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(youtube_url, download=False)
                    stream_url = info.get("url")
                    
                    if stream_url:
                        self._stream_urls[camera_id] = stream_url
                        self._url_timestamps[camera_id] = current_time
                        logger.info(f"[{camera_id}] Stream URL refreshed")
                        return stream_url
        
        except Exception as e:
            logger.error(f"[{camera_id}] Failed to get stream URL: {e}")
            # Clear cache on error
            self._stream_urls.pop(camera_id, None)
            self._url_timestamps.pop(camera_id, None)
        
        return None
    
    def _worker_loop(self, camera_id: str, youtube_url: str):
        """
        Main worker loop cho 1 camera
        Chạy liên tục, detect và update cache
        """
        logger.info(f"[{camera_id}] Worker started")
        stop_flag = self._stop_flags[camera_id]
        
        consecutive_failures = 0
        max_failures = 10
        
        cap = None
        last_url_refresh = 0
        
        while not stop_flag.is_set():
            try:
                # Refresh stream URL mỗi 5 giờ hoặc khi bị lỗi
                current_time = time.time()
                if (current_time - last_url_refresh > 18000) or consecutive_failures > 3:
                    stream_url = self.get_youtube_stream_url(youtube_url, camera_id)
                    if not stream_url:
                        logger.warning(f"[{camera_id}] No stream URL, retry in 10s")
                        time.sleep(10)
                        continue
                    
                    last_url_refresh = current_time
                    
                    # Close old capture
                    if cap:
                        try:
                            cap.release()
                        except Exception:
                            pass
                    
                    # Open new capture
                    with SuppressFFmpegOutput():
                        cap = cv2.VideoCapture(stream_url, cv2.CAP_FFMPEG)
                        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                        cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
                        cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000)
                
                # Read frame
                if not cap or not cap.isOpened():
                    consecutive_failures += 1
                    if consecutive_failures >= max_failures:
                        logger.error(f"[{camera_id}] Too many failures, stopping worker")
                        break
                    time.sleep(2)
                    continue
                
                ret, frame = cap.read()
                
                if not ret or frame is None:
                    consecutive_failures += 1
                    logger.debug(f"[{camera_id}] Failed to read frame ({consecutive_failures}/{max_failures})")
                    time.sleep(1)
                    continue
                
                # Reset failure counter
                consecutive_failures = 0
                
                # Detect vehicles với YOLO
                results = self.yolo_service.model(frame, verbose=False)[0]
                
                # Vẽ CHỈ vehicles lên frame (đồng nhất với count)
                annotated_frame = frame.copy()
                vehicle_count = 0
                
                for box in results.boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    # CHỈ xử lý vehicles với confidence >= 0.3 (giảm để detect xa hơn)
                    if class_id in self.yolo_service.VEHICLE_CLASSES and confidence >= 0.3:
                        vehicle_count += 1
                        
                        # Vẽ bbox
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
                        
                        # Class name mapping
                        class_names = {1: "bicycle", 2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}
                        class_name = class_names.get(class_id, f"class_{class_id}")
                        
                        # Màu cho mỗi loại xe
                        colors = {1: (0, 255, 255), 2: (0, 255, 0), 3: (255, 0, 0), 5: (255, 165, 0), 7: (128, 0, 128)}
                        color = colors.get(class_id, (255, 255, 255))
                        
                        # Vẽ bbox
                        cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                        
                        # Vẽ label
                        label = f"{class_name} {confidence:.2f}"
                        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                        y1_label = max(y1, label_size[1] + 10)
                        cv2.rectangle(annotated_frame, (x1, y1_label - label_size[1] - 10), 
                                    (x1 + label_size[0], y1_label), color, -1)
                        cv2.putText(annotated_frame, label, (x1, y1_label - 5), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                # Encode to JPEG
                ret_encode, buffer = cv2.imencode('.jpg', annotated_frame, 
                                                  [cv2.IMWRITE_JPEG_QUALITY, 85])
                
                if not ret_encode:
                    logger.warning(f"[{camera_id}] Failed to encode frame")
                    continue
                
                frame_bytes = buffer.tobytes()
                
                # Calculate stats
                frame_area = frame.shape[0] * frame.shape[1]
                density = self._safe_float(
                    self.yolo_service.calculate_density(vehicle_count, frame_area)
                )
                
                # Determine congestion status based on vehicle count
                if vehicle_count < 10:
                    congestion_status = "Clear"
                elif vehicle_count <= 15:
                    congestion_status = "Crowded"
                else:
                    congestion_status = "Jam"
                
                stats = {
                    "vehicle_count": vehicle_count,
                    "density": density,
                    "congestion_status": congestion_status,
                    "timestamp": datetime.utcnow().isoformat(),
                    "intersection_id": camera_id
                }
                
                # Update cache (thread-safe)
                with self._lock:
                    self.latest_frames[camera_id] = frame_bytes
                    self.latest_stats[camera_id] = stats
                
                # Control FPS (~10 FPS)
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"[{camera_id}] Worker error: {e}", exc_info=True)
                consecutive_failures += 1
                time.sleep(2)
        
        # Cleanup
        if cap:
            try:
                cap.release()
            except Exception:
                pass
        
        logger.info(f"[{camera_id}] Worker stopped")
    
    def _safe_float(self, value) -> float:
        """Convert value to safe float (handle NaN, None, inf)"""
        if value is None or not isinstance(value, (int, float)):
            return 0.0
        if math.isnan(value) or math.isinf(value):
            return 0.0
        return float(value)
    
    def start_worker(self, camera_id: str, youtube_url: str):
        """Start worker thread cho camera"""
        if camera_id in self._workers and self._workers[camera_id].is_alive():
            logger.info(f"[{camera_id}] Worker already running")
            return
        
        # Create stop flag
        self._stop_flags[camera_id] = threading.Event()
        
        # Create and start worker thread
        worker_thread = threading.Thread(
            target=self._worker_loop,
            args=(camera_id, youtube_url),
            name=f"YOLOWorker-{camera_id}",
            daemon=True
        )
        
        self._workers[camera_id] = worker_thread
        worker_thread.start()
        
        logger.info(f"[{camera_id}] Worker thread started")
    
    def stop_worker(self, camera_id: str):
        """Stop worker thread cho camera"""
        if camera_id not in self._stop_flags:
            return
        
        logger.info(f"[{camera_id}] Stopping worker...")
        self._stop_flags[camera_id].set()
        
        if camera_id in self._workers:
            self._workers[camera_id].join(timeout=5)
            del self._workers[camera_id]
        
        # Cleanup
        with self._lock:
            self.latest_frames.pop(camera_id, None)
            self.latest_stats.pop(camera_id, None)
        
        del self._stop_flags[camera_id]
    
    def stop_all_workers(self):
        """Stop all worker threads"""
        logger.info("Stopping all workers...")
        camera_ids = list(self._stop_flags.keys())
        
        for camera_id in camera_ids:
            self.stop_worker(camera_id)
        
        logger.info("All workers stopped")
    
    def get_latest_frame(self, camera_id: str) -> Optional[bytes]:
        """Get latest processed frame (thread-safe)"""
        with self._lock:
            return self.latest_frames.get(camera_id)
    
    def get_latest_stats(self, camera_id: str) -> Optional[dict]:
        """Get latest stats (thread-safe)"""
        with self._lock:
            return self.latest_stats.get(camera_id)
    
    def get_all_stats(self) -> Dict[str, dict]:
        """Get stats for all cameras (thread-safe)"""
        with self._lock:
            return self.latest_stats.copy()
    
    def is_worker_running(self, camera_id: str) -> bool:
        """Check if worker is running"""
        return (camera_id in self._workers and 
                self._workers[camera_id].is_alive())
