import logging
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timedelta
import numpy as np

logger = logging.getLogger(__name__)


class CorrelationService:
    """Service to calculate correlation matrix for traffic data"""
    
    @staticmethod
    def encode_congestion_status(status: str) -> int:
        """Encode congestion status to numerical value"""
        status_map = {
            'Clear': 10,
            'Crowded': 15,
            'Jam': 16
        }
        return status_map.get(status, 0)
    
    @staticmethod
    def get_correlation_matrix(
        db: Session,
        camera_id: str,
        hours_back: int = 24
    ) -> Optional[Dict]:
        """
        Calculate correlation matrix for a specific camera
        
        Args:
            db: Database session
            camera_id: Camera intersection ID
            hours_back: Number of hours of historical data to analyze
            
        Returns:
            Dictionary containing correlation matrix and metadata
        """
        try:
            # Query data from last N hours
            cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
            
            logger.info(f"Querying correlation data for {camera_id} from {cutoff_time}")
            
            query = text("""
                SELECT 
                    vehicle_count,
                    density_value,
                    congestion_status,
                    EXTRACT(HOUR FROM timestamp) as hour_of_day,
                    EXTRACT(DOW FROM timestamp) as day_of_week,
                    timestamp
                FROM traffic_density
                WHERE intersection_id = :camera_id
                    AND timestamp >= :cutoff_time
                ORDER BY timestamp DESC
                LIMIT 500
            """)
            
            result = db.execute(
                query,
                {"camera_id": camera_id, "cutoff_time": cutoff_time}
            )
            
            rows = result.fetchall()
            
            logger.info(f"Found {len(rows)} data points for {camera_id}")
            
            if len(rows) < 5:
                logger.warning(f"Not enough data for correlation matrix: {len(rows)} rows for camera {camera_id}")
                return None
            
            # Extract data into lists
            vehicle_counts = []
            density_values = []
            congestion_encoded = []
            hours = []
            days = []
            
            for row in rows:
                vehicle_counts.append(float(row[0]) if row[0] is not None else 0)
                density_values.append(float(row[1]) if row[1] is not None else 0)
                congestion_encoded.append(
                    CorrelationService.encode_congestion_status(row[2])
                )
                hours.append(float(row[3]) if row[3] is not None else 0)
                days.append(float(row[4]) if row[4] is not None else 0)
            
            # Create data matrix
            data_matrix = np.array([
                vehicle_counts,
                density_values,
                congestion_encoded,
                hours,
                days
            ])
            
            # Calculate correlation matrix
            correlation_matrix = np.corrcoef(data_matrix)
            
            # Replace NaN and Inf values with 0 for JSON serialization
            correlation_matrix = np.nan_to_num(correlation_matrix, nan=0.0, posinf=0.0, neginf=0.0)
            
            # Convert to list for JSON serialization
            correlation_list = correlation_matrix.tolist()
            
            # Feature names
            features = [
                "Vehicle Count",
                "Density Value", 
                "Congestion Level",
                "Hour of Day",
                "Day of Week"
            ]
            
            # Calculate basic statistics
            stats = {
                "vehicle_count": {
                    "mean": float(np.nan_to_num(np.mean(vehicle_counts), nan=0.0)),
                    "std": float(np.nan_to_num(np.std(vehicle_counts), nan=0.0)),
                    "min": float(np.nan_to_num(np.min(vehicle_counts), nan=0.0)),
                    "max": float(np.nan_to_num(np.max(vehicle_counts), nan=0.0))
                },
                "density_value": {
                    "mean": float(np.nan_to_num(np.mean(density_values), nan=0.0)),
                    "std": float(np.nan_to_num(np.std(density_values), nan=0.0)),
                    "min": float(np.nan_to_num(np.min(density_values), nan=0.0)),
                    "max": float(np.nan_to_num(np.max(density_values), nan=0.0))
                }
            }
            
            return {
                "camera_id": camera_id,
                "correlation_matrix": correlation_list,
                "features": features,
                "data_points": len(rows),
                "hours_analyzed": hours_back,
                "statistics": stats,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating correlation matrix: {e}", exc_info=True)
            return None
    
    @staticmethod
    def get_top_correlations(
        correlation_data: Dict,
        threshold: float = 0.5
    ) -> List[Dict]:
        """
        Extract top correlations from correlation matrix
        
        Args:
            correlation_data: Correlation matrix data
            threshold: Minimum correlation value to include
            
        Returns:
            List of significant correlations
        """
        if not correlation_data:
            return []
        
        matrix = correlation_data.get("correlation_matrix", [])
        features = correlation_data.get("features", [])
        
        correlations = []
        n = len(matrix)
        
        for i in range(n):
            for j in range(i + 1, n):
                corr_value = matrix[i][j]
                # Skip NaN and Inf values
                if not np.isfinite(corr_value):
                    corr_value = 0.0
                if abs(corr_value) >= threshold:
                    correlations.append({
                        "feature1": features[i],
                        "feature2": features[j],
                        "correlation": round(float(corr_value), 3),
                        "strength": "Strong" if abs(corr_value) >= 0.7 else "Moderate"
                    })
        
        # Sort by absolute correlation value
        correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)
        
        return correlations
