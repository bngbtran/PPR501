"""
Forecast API Routes
===================
Các endpoints cho Forecast:
- GET /api/forecast/roads - Lấy danh sách tuyến đường
- GET /api/forecast/dates - Lấy danh sách ngày có dữ liệu
- GET /api/forecast/generate - Generate forecast cho 3 ngày tiếp theo
- GET /api/forecast/daily-timeline - Lấy daily timeline (0h-23h)
- GET /api/forecast/weekly-timeline - Lấy weekly timeline (7 ngày)
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from app.database import get_db
from app.schemas import (
    ForecastResponse,
    DailyTimelineResponse,
    WeeklyTimelineResponse,
    RoadsResponse,
    DatesResponse,
    WeeklyAverageResponse,
    NextDayPredictionResponse,
    HourlyAverageResponse,
    NextHourPredictionResponse
)
from services.forecast_service import ForecastService

router = APIRouter(prefix="/api/forecast", tags=["Forecast"])


@router.get("/roads", response_model=RoadsResponse)
def get_roads(db: Session = Depends(get_db)):
    """
    Lấy danh sách tất cả các tuyến đường (intersection_id) từ database
    
    Returns:
        RoadsResponse - Danh sách tên tuyến đường
    """
    try:
        roads = ForecastService.get_unique_roads(db)
        return RoadsResponse(roads=roads)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting roads: {str(e)}")


@router.get("/dates", response_model=DatesResponse)
def get_dates(db: Session = Depends(get_db)):
    """
    Lấy danh sách các ngày có dữ liệu từ database
    
    Returns:
        DatesResponse - Danh sách ngày (YYYY-MM-DD)
    """
    try:
        dates = ForecastService.get_available_dates(db)
        return DatesResponse(dates=dates)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting dates: {str(e)}")


@router.get("/generate", response_model=ForecastResponse)
def generate_forecast(
    road: str = Query(..., description="Tên tuyến đường (intersection_id)"),
    base_date: str = Query(..., description="Ngày cơ sở để tính forecast (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Generate forecast cho 3 ngày tiếp theo từ base_date
    
    Args:
        road: Tên tuyến đường
        base_date: Ngày cơ sở (YYYY-MM-DD)
        
    Returns:
        ForecastResponse - 72 forecast items (3 ngày x 24 giờ)
    """
    try:
        # Parse date
        try:
            base = datetime.strptime(base_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

        # Generate forecast
        forecasts = ForecastService.generate_forecast_for_next_3_days(db, road, base)

        if not forecasts:
            raise HTTPException(status_code=404, detail=f"No data available for road: {road}")

        return ForecastResponse(
            road=road,
            base_date=base_date,
            forecasts=forecasts
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating forecast: {str(e)}")


@router.get("/daily-timeline", response_model=DailyTimelineResponse)
def get_daily_timeline(
    road: str = Query(..., description="Tên tuyến đường"),
    date: str = Query(..., description="Ngày cần tạo timeline (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Lấy daily timeline (0h-23h) với phân biệt past/future
    
    Args:
        road: Tên tuyến đường
        date: Ngày cần tạo timeline (YYYY-MM-DD)
        
    Returns:
        DailyTimelineResponse - Timeline 24 giờ
    """
    try:
        # Parse date
        try:
            target_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

        # Generate forecast trước (cần cho future data)
        forecasts = ForecastService.generate_forecast_for_next_3_days(db, road, target_date)

        # Generate daily timeline
        timeline = ForecastService.generate_daily_timeline(db, road, target_date, forecasts)

        return DailyTimelineResponse(
            road=road,
            date=date,
            timeline=timeline
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting daily timeline: {str(e)}")


@router.get("/weekly-timeline", response_model=WeeklyTimelineResponse)
def get_weekly_timeline(
    road: str = Query(..., description="Tên tuyến đường"),
    base_date: str = Query(..., description="Ngày cơ sở (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Lấy weekly timeline (7 ngày: -3 đến +3 từ base_date)
    
    Args:
        road: Tên tuyến đường
        base_date: Ngày cơ sở (YYYY-MM-DD)
        
    Returns:
        WeeklyTimelineResponse - Timeline 7 ngày
    """
    try:
        # Parse date
        try:
            base = datetime.strptime(base_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

        # Generate forecast trước (cần cho future data)
        forecasts = ForecastService.generate_forecast_for_next_3_days(db, road, base)

        # Generate weekly timeline
        timeline = ForecastService.generate_weekly_timeline(db, road, base, forecasts)

        return WeeklyTimelineResponse(
            road=road,
            base_date=base_date,
            timeline=timeline
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting weekly timeline: {str(e)}")


@router.get("/weekly-average", response_model=WeeklyAverageResponse)
def get_weekly_average(
    intersection_id: str = Query(..., description="ID của intersection (ví dụ: TEST_STREAM_001)"),
    db: Session = Depends(get_db)
):
    """
    Lấy trung bình vehicle_count theo ngày trong tuần (Thứ 2-7, CN)
    Chỉ hiển thị các ngày có đủ dữ liệu
    
    Args:
        intersection_id: ID của intersection
        
    Returns:
        WeeklyAverageResponse - Trung bình theo ngày trong tuần
    """
    try:
        result = ForecastService.get_weekly_average_by_day_of_week(db, intersection_id)
        return WeeklyAverageResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy trung bình theo tuần: {str(e)}")


@router.get("/next-day-prediction", response_model=NextDayPredictionResponse)
def get_next_day_prediction(
    intersection_id: str = Query(..., description="ID của intersection (ví dụ: TEST_STREAM_001)"),
    db: Session = Depends(get_db)
):
    """
    Dự đoán vehicle_count cho ngày tiếp theo dựa trên trung bình theo ngày trong tuần
    
    Args:
        intersection_id: ID của intersection
        
    Returns:
        NextDayPredictionResponse - Dự đoán cho ngày tiếp theo
    """
    try:
        result = ForecastService.predict_next_day(db, intersection_id)
        return NextDayPredictionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi dự đoán ngày tiếp theo: {str(e)}")


@router.get("/hourly-average", response_model=HourlyAverageResponse)
def get_hourly_average(
    intersection_id: str = Query(..., description="ID của intersection (ví dụ: TEST_STREAM_001)"),
    date: Optional[str] = Query(None, description="Ngày cần lấy dữ liệu (YYYY-MM-DD, mặc định: hôm nay)"),
    db: Session = Depends(get_db)
):
    """
    Lấy trung bình vehicle_count theo giờ trong ngày (0-23h)
    
    Args:
        intersection_id: ID của intersection
        date: Ngày cần lấy dữ liệu (YYYY-MM-DD, mặc định: hôm nay)
        
    Returns:
        HourlyAverageResponse - Trung bình theo giờ (0-23h)
    """
    try:
        target_date = None
        if date:
            try:
                target_date = datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(status_code=400, detail="Định dạng ngày không hợp lệ. Sử dụng YYYY-MM-DD")
        
        result = ForecastService.get_hourly_average_for_day(db, intersection_id, target_date)
        return HourlyAverageResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy trung bình theo giờ: {str(e)}")


@router.get("/next-hour-prediction", response_model=NextHourPredictionResponse)
def get_next_hour_prediction(
    intersection_id: str = Query(..., description="ID của intersection (ví dụ: TEST_STREAM_001)"),
    date: Optional[str] = Query(None, description="Ngày cần dự đoán (YYYY-MM-DD, mặc định: hôm nay)"),
    db: Session = Depends(get_db)
):
    """
    Dự đoán vehicle_count cho giờ tiếp theo nếu database không có data
    
    Args:
        intersection_id: ID của intersection
        date: Ngày cần dự đoán (YYYY-MM-DD, mặc định: hôm nay)
        
    Returns:
        NextHourPredictionResponse - Dự đoán cho giờ tiếp theo
    """
    try:
        target_date = None
        if date:
            try:
                target_date = datetime.strptime(date, "%Y-%m-%d")
                # Thêm giờ hiện tại nếu chỉ có ngày
                now = datetime.now()
                target_date = target_date.replace(hour=now.hour, minute=now.minute, second=now.second)
            except ValueError:
                raise HTTPException(status_code=400, detail="Định dạng ngày không hợp lệ. Sử dụng YYYY-MM-DD")
        
        result = ForecastService.predict_next_hour(db, intersection_id, target_date)
        return NextHourPredictionResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi dự đoán giờ tiếp theo: {str(e)}")
