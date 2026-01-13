from sqlalchemy import Column, Integer, String, Float, DateTime
from app.database import Base
from datetime import datetime


class TrafficDensity(Base):
    """
    ORM model for traffic_density table
    """
    __tablename__ = "traffic_density"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    intersection_id = Column(String, index=True, nullable=False)  # ID area
    density_value = Column(Float, nullable=False)  # density value (vehicles/km or %)
    vehicle_count = Column(Integer, default=0)  # Number of detected vehicles
    congestion_status = Column(String, default="Clear")  # Status: Clear, Crowded, Jam
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)  # Timestamp of record