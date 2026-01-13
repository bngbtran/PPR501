from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from services.line_chart_services.daily_service import DailyLineService
from services.line_chart_services.weekly_service import WeeklyLineService
from services.line_chart_services.monthly_service import MonthlyLineService
router = APIRouter(prefix="/api/traffic-charts", tags=["Traffic Charts"])


@router.get("/daily")
def daily_line_chart(
    intersection_id: str = Query(
        ...,
        description="Intersection ID or group (e.g. DANANG_HAN_RIVER_BRIDGE, HAN_RIVER)",
    ),
    date: Optional[str] = Query(
        None, description="Target date YYYY-MM-DD (defaults to today if omitted)"
    ),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d") if date else datetime.utcnow()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    return DailyLineService.get_daily_traffic(db, intersection_id, target_date)


@router.get("/weekly")
def weekly_line_chart(
    intersection_id: str = Query(
        ...,
        description="Intersection ID or group (e.g. DANANG_DRAGON_BRIDGE, DRAGON_BRIDGE)",
    ),
    week_start: Optional[str] = Query(
        None,
        description="Week start Monday YYYY-MM-DD (defaults to current week's Monday)",
    ),
    include_historical_profile: bool = Query(
        True, description="Include historical weekday average profile overlay"
    ),
    historical_months_back: int = Query(
        3, ge=0, le=12, description="How many months back for historical overlay"
    ),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    try:
        if week_start:
            start = datetime.strptime(week_start, "%Y-%m-%d")
        else:
            today = datetime.utcnow()
            start = today - timedelta(days=today.weekday())  # Monday
            start = start.replace(hour=0, minute=0, second=0, microsecond=0)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    return WeeklyLineService.get_weekly_traffic(
        db,
        intersection_id,
        start,
        include_historical_profile=include_historical_profile,
        historical_months_back=historical_months_back,
    )


@router.get("/monthly")
def monthly_line_chart(
    intersection_id: str = Query(..., description="Intersection ID or group"),
    year: Optional[int] = Query(None, description="Year (defaults to current year)"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Month 1-12 (defaults to current month)"),
    include_historical_overlay: bool = Query(
        True, description="Include weekly overlay averaged across previous months"
    ),
    historical_months_back: int = Query(
        3, ge=0, le=12, description="How many months back to compute overlay"
    ),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    now = datetime.utcnow()
    y = year or now.year
    m = month or now.month
    if not (1 <= m <= 12):
        raise HTTPException(status_code=400, detail="Month must be between 1 and 12")

    return MonthlyLineService.get_monthly_traffic(
        db,
        intersection_id,
        y,
        m,
        include_historical_overlay=include_historical_overlay,
        historical_months_back=historical_months_back,
    )