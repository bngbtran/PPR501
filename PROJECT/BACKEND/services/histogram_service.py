from sqlalchemy.orm import Session
from app.models import TrafficDensity
from sqlalchemy import func

class HistogramService:
    def __init__(self):
        pass

    def get_histogram_data(self, db: Session):
        subquery = (
            db.query(
                TrafficDensity.intersection_id,
                func.max(TrafficDensity.timestamp).label("max_ts")
            )
            .group_by(TrafficDensity.intersection_id)
            .subquery()
        )

        results = (
            db.query(
                TrafficDensity.id,
                TrafficDensity.intersection_id,
                TrafficDensity.vehicle_count,
                TrafficDensity.density_value,
                TrafficDensity.congestion_status,
                TrafficDensity.timestamp
            )
            .join(
                subquery,
                (TrafficDensity.intersection_id == subquery.c.intersection_id) &
                (TrafficDensity.timestamp == subquery.c.max_ts)
            )
            .all()
        )

        return [
            {
                "id": r.id,
                "intersection_id": r.intersection_id,
                "vehicle_count": r.vehicle_count,
                "density_value": r.density_value,
                "congestion_status": r.congestion_status,
                "timestamp": r.timestamp.isoformat() if r.timestamp else None
            }
            for r in results
        ]
