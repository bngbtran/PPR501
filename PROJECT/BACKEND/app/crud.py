# app/crud.py
"""
CRUD operations cho database
"""
from sqlalchemy.orm import Session
from app import models, schemas
from datetime import datetime
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

def create_traffic_density(db: Session, data: schemas.TrafficDensityCreate) -> models.TrafficDensity:
    """
    Create a new record in the traffic_density table
    """
    try:
        db_record = models.TrafficDensity(
            intersection_id=data.intersection_id,
            density_value=data.density_value,
            vehicle_count=data.vehicle_count,
            congestion_status=data.congestion_status,
            timestamp=data.timestamp or datetime.utcnow()
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        logger.info(f"Saved traffic density record for {data.intersection_id}")
        return db_record
    except Exception as e:
        logger.error(f"Error saving traffic density: {e}")
        db.rollback()
        raise

def get_traffic_density_by_intersection(
    db: Session, 
    intersection_id: str, 
    limit: int = 100
) -> List[models.TrafficDensity]:
    """
    Get traffic density data by intersection_id
    """
    return db.query(models.TrafficDensity)\
        .filter(models.TrafficDensity.intersection_id == intersection_id)\
        .order_by(models.TrafficDensity.timestamp.desc())\
        .limit(limit)\
        .all()

def get_latest_traffic_density(db: Session, intersection_id: str) -> Optional[models.TrafficDensity]:
    """
    Get the latest traffic density data by intersection_id
    """
    return db.query(models.TrafficDensity)\
        .filter(models.TrafficDensity.intersection_id == intersection_id)\
        .order_by(models.TrafficDensity.timestamp.desc())\
        .first()

def get_traffic_density_by_timerange(
    db: Session,
    intersection_id: str,
    start_time: datetime,
    end_time: datetime
) -> List[models.TrafficDensity]:
    """
    Get traffic density data within a time range
    """
    return db.query(models.TrafficDensity)\
        .filter(
            models.TrafficDensity.intersection_id == intersection_id,
            models.TrafficDensity.timestamp >= start_time,
            models.TrafficDensity.timestamp <= end_time
        )\
        .order_by(models.TrafficDensity.timestamp.asc())\
        .all()

def delete_old_records(db: Session, days: int = 30) -> int:
    """
    Delete records older than specified number of days from traffic_density table
    """
    from datetime import timedelta
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    try:
        deleted_count = db.query(models.TrafficDensity)\
            .filter(models.TrafficDensity.timestamp < cutoff_date)\
            .delete()
        db.commit()
        logger.info(f"Deleted {deleted_count} old records")
        return deleted_count
    except Exception as e:
        logger.error(f"Error deleting old records: {e}")
        db.rollback()
        return 0

def get_latest_histogram(db: Session):
    """
    Lấy vehicle_count mới nhất của từng intersection từ traffic_density
    """
    from sqlalchemy import func

    subquery = (
        db.query(
            models.TrafficDensity.intersection_id,
            func.max(models.TrafficDensity.timestamp).label("max_ts")
        )
        .group_by(models.TrafficDensity.intersection_id)
        .subquery()
    )

    results = (
        db.query(models.TrafficDensity.intersection_id, models.TrafficDensity.vehicle_count)
        .join(
            subquery,
            (models.TrafficDensity.intersection_id == subquery.c.intersection_id) &
            (models.TrafficDensity.timestamp == subquery.c.max_ts)
        )
        .all()
    )

    return [{"intersection_id": r.intersection_id, "vehicle_count": r.vehicle_count} for r in results]
