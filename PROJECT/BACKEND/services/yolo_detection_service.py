import numpy as np
import torch  
from ultralytics import YOLO
from ultralytics.nn.tasks import DetectionModel
from typing import Dict, List, Tuple
import logging
import time

logger = logging.getLogger(__name__)

# Monkey patch torch.load to use weights_only=False for YOLO models
_original_torch_load = torch.load
def _patched_torch_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(*args, **kwargs)
torch.load = _patched_torch_load


class YOLODetectionService:
    """
    Service  to handle YOLO vehicle detection and traffic analysis
    """

    VEHICLE_CLASSES = {2, 3, 5, 7, 1}  # car, motorcycle, bus, truck, bicycle

    # Traffic jam detection thresholds
    STATIONARY_VEHICLE_THRESHOLD = 20  # Minimum number of stationary vehicles
    MOVEMENT_THRESHOLD = 30  # Pixels - if movement < 30 pixels, consider stationary

    def __init__(self, model_name: str = "yolov8n.pt"):
        """
        Initialize YOLO model
        """
        try:
            self.model = YOLO(model_name)
            logger.info(f"YOLO model {model_name} loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise

    def detect_vehicles_with_positions(
        self, frame: np.ndarray, confidence_threshold: float = 0.5
    ) -> Dict:
        """
        Detect vehicles in the frame and return their positions
        """
        try:
            # Run YOLO detection
            results = self.model(frame, verbose=False)[0]

            # Count total vehicles and store positions
            total_vehicles = 0
            vehicle_positions = []

            for box in results.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                # Only count vehicles with sufficient confidence
                if class_id in self.VEHICLE_CLASSES and confidence >= confidence_threshold:
                    total_vehicles += 1

                    # Get bounding box coordinates (center point)
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    center_x = (x1 + x2) / 2
                    center_y = (y1 + y2) / 2

                    vehicle_positions.append(
                        {
                            "x": float(center_x),
                            "y": float(center_y),
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                        }
                    )

            return {
                "total_vehicles": total_vehicles,
                "positions": vehicle_positions,
                "frame_shape": frame.shape,
            }

        except Exception as e:
            logger.error(f"Error detecting vehicles: {e}")
            return {"total_vehicles": 0, "positions": [], "error": str(e)}

    def count_stationary_vehicles(
        self, positions_frame1: List[Dict], positions_frame2: List[Dict]
    ) -> int:
        """
        Count the number of stationary vehicles between 2 frames
        """
        if not positions_frame1 or not positions_frame2:
            return 0

        stationary_count = 0

        # Compare vehicle positions between 2 frames
        for pos1 in positions_frame1:
            # Find the nearest vehicle in frame 2
            min_distance = float("inf")

            for pos2 in positions_frame2:
                # Calculate Euclidean distance
                distance = np.sqrt((pos1["x"] - pos2["x"]) ** 2 + (pos1["y"] - pos2["y"]) ** 2)
                min_distance = min(min_distance, distance)

            # If distance < threshold, consider vehicle stationary
            if min_distance < self.MOVEMENT_THRESHOLD:
                stationary_count += 1

        return stationary_count

    def detect_traffic_jam(self, frame_getter, num_samples: int = 3, sample_interval: int = 2) -> Tuple[int, bool]:
        """
        Detect traffic jam by analyzing multiple frames
        """
        try:
            # Get the first frame
            frame1 = frame_getter()
            if frame1 is None:
                return 0, False

            detection1 = self.detect_vehicles_with_positions(frame1)

            # Wait and get the second frame
            time.sleep(sample_interval)
            frame2 = frame_getter()
            if frame2 is None:
                return detection1["total_vehicles"], False

            detection2 = self.detect_vehicles_with_positions(frame2)

            # Count stationary vehicles
            stationary_vehicles = self.count_stationary_vehicles(
                detection1["positions"], detection2["positions"]
            )

            # Detect traffic jam: > 20 stationary vehicles
            is_jammed = stationary_vehicles > self.STATIONARY_VEHICLE_THRESHOLD

            if is_jammed:
                logger.warning(
                    f"TRAFFIC JAM DETECTED! {stationary_vehicles} stationary vehicles "
                    f"(threshold: {self.STATIONARY_VEHICLE_THRESHOLD})"
                )

            return stationary_vehicles, is_jammed

        except Exception as e:
            logger.error(f"Error detecting traffic jam: {e}")
            return 0, False

    def calculate_density(self, total_vehicles: int, frame_area: int) -> float:
        """
        Calculate traffic density
        """
        if frame_area == 0:
            return 0.0

        density = (total_vehicles / frame_area) * 1000
        return round(density, 4)

    def get_congestion_status(
    self, total_vehicles: int, stationary_vehicles: int = 0, is_jammed: bool = False
    ) -> str:
        """
        Logic:
        - Clear: < 10 vehicles
        - Crowded: 10 - 15 vehicles
        - Jam: > 15 vehicles
        """

        if is_jammed:
            return "Jam"
        
        if total_vehicles < 10:
            return "Clear"
        elif total_vehicles <= 15:
            return "Crowded"
        else:
            return "Jam"

    def process_frame(
        self,
        frame: np.ndarray,
        intersection_id: str = "LIVE_001",
        stationary_vehicles: int = 0,
        is_jammed: bool = False,
    ) -> Dict:
        """Process frame: detect vehicles, calculate density, determine status"""
        detection_result = self.detect_vehicles_with_positions(frame)
        frame_area = frame.shape[0] * frame.shape[1]
        density = self.calculate_density(detection_result["total_vehicles"], frame_area)
        status = self.get_congestion_status(detection_result["total_vehicles"], stationary_vehicles, is_jammed)

        return {
            "intersection_id": intersection_id,
            "total_vehicles": detection_result["total_vehicles"],
            "stationary_vehicles": stationary_vehicles,
            "density_value": density,
            "congestion_status": status,
            "is_jammed": is_jammed,
            "frame_area": frame_area,
        }
