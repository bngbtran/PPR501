# api/trend_routes.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from services.trend_analysis_service import TrendAnalysisService
from app.database import get_db

router = APIRouter(prefix="/api/trends", tags=["Trend Analysis"])

@router.get("/weekly/{intersection_id}")
def get_weekly_trends(
    intersection_id: str,
    weeks_back: Optional[int] = 12,
    db: Session = Depends(get_db)
):
    """
    Get weekly traffic trend analysis for a specific intersection.
    
    Args:
        intersection_id: ID of the intersection to analyze
        weeks_back: Number of weeks of historical data to include (default: 12)
    """
    try:
        return TrendAnalysisService.get_weekly_trend_analysis(
            db=db,
            intersection_id=intersection_id,
            weeks_back=weeks_back
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/monthly/{intersection_id}")
def get_monthly_trends(
    intersection_id: str,
    months_back: Optional[int] = 12,
    db: Session = Depends(get_db)
):
    """
    Get monthly traffic trend analysis for a specific intersection.
    
    Args:
        intersection_id: ID of the intersection to analyze
        months_back: Number of months of historical data to include (default: 12)
    """
    try:
        return TrendAnalysisService.get_monthly_trend_analysis(
            db=db,
            intersection_id=intersection_id,
            months_back=months_back
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))