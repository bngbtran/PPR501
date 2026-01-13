import os
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class StreamConfig:
    """Configuration for a single live stream"""
    intersection_id: str
    youtube_url: str
    enabled: bool = True
    interval_minutes: int = 5
    description: str = ""
    
    def __post_init__(self):
        """Validate configuration"""
        if not self.intersection_id:
            raise ValueError("intersection_id cannot be empty")
        if not self.youtube_url or self.youtube_url.startswith("YOUR_"):
            raise ValueError(f"Invalid YouTube URL for {self.intersection_id}")
        if self.interval_minutes < 1:
            raise ValueError("interval_minutes must be at least 1")

def get_live_streams_config() -> List[Dict[str, Any]]:
    """
    Get live streams configuration.
    Supports environment variables for sensitive data.
    """
    
    # Default configuration (can be overridden by environment variables)
    streams = [
        {
            "intersection_id": "TEST_STREAM_001",
            "youtube_url": "https://www.youtube.com/live/xCNRP131kNY?si=8OSKCvjTWSO1gFOj",
            "enabled": "true",
            "interval_minutes": 0.5,
            "description": "Camera cổng trường Nguyễn Huệ Đà Nẵng"
        },
        {
            "intersection_id": "TEST_STREAM_002",
            "youtube_url": "https://www.youtube.com/live/muijHPW82vI?si=97PkFOBoRzOsTsHU",
            "enabled": "true",
            "interval_minutes": 0.5,
            "description": "Camera cổng Sau bệnh viện C Đà Nẵng"
        },
        {
            "intersection_id": "TEST_STREAM_003",
            "youtube_url": "https://www.youtube.com/live/sECNGJvGpwA?si=sFltqgTIyiwwxZB2",
            "enabled": True,
            "interval_minutes": 0.5,
            "description": "Trường Tiểu Học Lý Tự Trọng - PTZ"
        },
        {
            "intersection_id": "TEST_STREAM_004",
            "youtube_url": "https://www.youtube.com/live/E1tVeHIk-L8?si=4Mt4g3RWYlW5Wshq",
            "enabled": "true",
            "interval_minutes": 0.5,
            "description": "Trường Tiểu Học Lý Tự Trọng hướng cầu sông HÀN"
        },
        {
            "intersection_id": "TEST_STREAM_005",
            "youtube_url": "https://www.youtube.com/live/-IxAqwf2pIY?si=QUaJ-TStXnmeXQpf",
            "enabled": True,
            "interval_minutes": 0.5,
            "description": "CỔNG TRƯỜNG LÝ TỰ TRỌNG -12 LÝ TỰ TRỌNG"
        },
    ]
    
    # Filter only enabled streams
    return [s for s in streams if s.get("enabled", True)]


# Use this in your application
LIVE_STREAMS_CONFIG = get_live_streams_config()
# YOLO model selection
YOLO_MODEL = os.getenv("YOLO_MODEL", "yolov8n.pt")  # yolov8n.pt (fast), yolov8s.pt, yolov8m.pt (accurate)

# Detection confidence threshold (0.0 - 1.0)
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.5"))

# Vehicle class mapping (COCO dataset)
VEHICLE_CLASSES = {
    2: 'car',
    3: 'motorcycle',
    5: 'bus',
    7: 'truck',
    1: 'bicycle'
}

# Traffic status thresholds
TRAFFIC_THRESHOLDS = {
    "Clear": 10,     
    "Crowded": 15,   
    "Jam": 16,        
}

# Default monitoring interval (minutes)
DEFAULT_INTERVAL_MINUTES = int(os.getenv("INTERVAL_MINUTES", "5"))
# Maximum retry attempts for stream connection
MAX_RETRY_ATTEMPTS = int(os.getenv("MAX_RETRY_ATTEMPTS", "3"))
# Retry delay (seconds)
RETRY_DELAY_SECONDS = int(os.getenv("RETRY_DELAY_SECONDS", "60"))
# Frame capture timeout (seconds)
FRAME_CAPTURE_TIMEOUT = int(os.getenv("FRAME_CAPTURE_TIMEOUT", "30"))

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
            "level": "INFO",
        },
    },
    "root": {
        "level": os.getenv("LOG_LEVEL", "INFO"),
        "handlers": ["console"],
    },
    "loggers": {
        "app": {
            "level": "DEBUG",
            "handlers": ["console"],
            "propagate": False,
        },
        "services": {
            "level": "DEBUG",
            "handlers": ["console"],
            "propagate": False,
        },
    },
}

def validate_config():
    """Validate all configuration settings"""
    errors = []
    
    # Check YOLO model
    valid_models = ["yolov8n.pt", "yolov8s.pt", "yolov8m.pt", "yolov8l.pt", "yolov8x.pt"]
    if YOLO_MODEL not in valid_models:
        errors.append(f"Invalid YOLO_MODEL: {YOLO_MODEL}. Must be one of {valid_models}")
    
    # Check confidence threshold
    if not 0.0 <= CONFIDENCE_THRESHOLD <= 1.0:
        errors.append(f"CONFIDENCE_THRESHOLD must be between 0.0 and 1.0, got {CONFIDENCE_THRESHOLD}")
    
    # Check streams configuration
    if not LIVE_STREAMS_CONFIG:
        errors.append("No enabled live streams configured")
    
    for stream in LIVE_STREAMS_CONFIG:
        if "YOUR_" in stream.get("youtube_url", ""):
            errors.append(f"Stream {stream.get('intersection_id')} has placeholder URL")
    
    if errors:
        raise ValueError("Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))
    
    return True


def print_config():
    """Print current configuration (for debugging)"""
    print("=" * 60)
    print("Traffic Monitoring - Configuration")
    print("=" * 60)
    print(f"YOLO Model: {YOLO_MODEL}")
    print(f"Confidence Threshold: {CONFIDENCE_THRESHOLD}")
    print(f"Default Interval: {DEFAULT_INTERVAL_MINUTES} minutes")
    print(f"Max Retry Attempts: {MAX_RETRY_ATTEMPTS}")
    print(f"\nConfigured Streams ({len(LIVE_STREAMS_CONFIG)}):")
    for i, stream in enumerate(LIVE_STREAMS_CONFIG, 1):
        print(f"  {i}. {stream['intersection_id']}")
        print(f"     URL: {stream['youtube_url'][:50]}...")
        print(f"     Interval: {stream['interval_minutes']} min")
        print(f"     Status: {'Enabled' if stream['enabled'] else 'Disabled'}")
    print("=" * 60)


if __name__ == "__main__":
    # Test configuration when running this file directly
    try:
        validate_config()
        print_config()
    except ValueError as e:
        print(f"Configuration Error:\n{e}")

