import os
import sys
import warnings

# Suppress all FFmpeg/OpenCV warnings and errors in stderr
os.environ['OPENCV_FFMPEG_LOGLEVEL'] = '-8'
os.environ['OPENCV_LOG_LEVEL'] = 'SILENT'
os.environ['OPENCV_VIDEOIO_DEBUG'] = '0'
os.environ['OPENCV_FFMPEG_CAPTURE_OPTIONS'] = 'rtsp_transport;udp'

# Suppress Python warnings
warnings.filterwarnings('ignore')

import cv2
import logging
from typing import Optional, Dict
import yt_dlp
import numpy as np
from services.yolo_detection_service import YOLODetectionService

cv2.setLogLevel(0)
logger = logging.getLogger(__name__)

# Redirect stderr to suppress FFmpeg output
class SuppressFFmpegOutput:
    def __enter__(self):
        self._original_stderr = sys.stderr
        sys.stderr = open(os.devnull, 'w')
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stderr.close()
        sys.stderr = self._original_stderr


class CameraStreamService:
    """Service to handle individual camera streams for web display"""
    
    def __init__(self, yolo_model: str = "yolov8n.pt"):
        self.yolo_service = YOLODetectionService(model_name=yolo_model)
        self.stream_urls: Dict[str, str] = {}  # Cache for YouTube stream URLs
        self.last_frames: Dict[str, np.ndarray] = {}  # Cache for last captured frames
        
    def get_youtube_stream_url(self, youtube_url: str, camera_id: str, force_refresh: bool = False) -> Optional[str]:
        """Get direct stream URL from YouTube live URL with caching"""
        # Check cache first (unless forced refresh)
        if not force_refresh and camera_id in self.stream_urls:
            return self.stream_urls[camera_id]
            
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
                        self.stream_urls[camera_id] = stream_url
                        logger.info(f"[{camera_id}] Stream URL refreshed")
                        
                    return stream_url

        except Exception as e:
            # Clear cache on error to force refresh next time
            self.stream_urls.pop(camera_id, None)
            logger.warning(f"[{camera_id}] Stream URL fetch failed, will retry")
            return None
    
    def capture_and_process_frame(
        self, 
        stream_url: str, 
        camera_id: str,
        retry_count: int = 2
    ) -> Optional[bytes]:
        """
        Capture a frame from the stream, process with YOLO, and return as JPEG bytes
        """
        cap = None
        
        for attempt in range(retry_count):
            try:
                with SuppressFFmpegOutput():
                    cap = cv2.VideoCapture(stream_url, cv2.CAP_FFMPEG)
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)  # 5 sec timeout
                    cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000)
                    
                    if not cap.isOpened():
                        if attempt == retry_count - 1:  # Only log on last attempt
                            logger.debug(f"[{camera_id}] Stream temporarily unavailable")
                        cap.release()
                        continue

                    ret, frame = cap.read()
                    cap.release()

                    if ret and frame is not None:
                        # Process frame with YOLO detection
                        processed_frame = self.yolo_service.detect_and_draw(frame)
                        
                        # Cache the frame
                        self.last_frames[camera_id] = processed_frame
                        
                        # Encode to JPEG
                        ret, buffer = cv2.imencode('.jpg', processed_frame, 
                                                  [cv2.IMWRITE_JPEG_QUALITY, 85])
                        
                        if ret:
                            return buffer.tobytes()
                        
            except Exception:
                # Silently handle errors and rely on cache
                if cap:
                    try:
                        cap.release()
                    except:
                        pass

        # If all attempts failed, return last cached frame if available
        if camera_id in self.last_frames:
            ret, buffer = cv2.imencode('.jpg', self.last_frames[camera_id],
                                      [cv2.IMWRITE_JPEG_QUALITY, 85])
            if ret:
                return buffer.tobytes()
                
        return None
    
    def clear_cache(self, camera_id: Optional[str] = None):
        """Clear cached stream URLs and frames"""
        if camera_id:
            self.stream_urls.pop(camera_id, None)
            self.last_frames.pop(camera_id, None)
        else:
            self.stream_urls.clear()
            self.last_frames.clear()
