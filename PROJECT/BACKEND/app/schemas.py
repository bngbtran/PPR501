# app/schemas.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, List

class TrafficDensityBase(BaseModel):
    """Base schema for Traffic Density"""
    intersection_id: str = Field(..., description="ID of the intersection")
    density_value: float = Field(..., description="Traffic density value")
    vehicle_count: int = Field(default=0, description="Number of vehicles")
    congestion_status: str = Field(default="normal", description="Status: Clear, Crowded, Jam")

class TrafficDensityCreate(TrafficDensityBase):
    """Schema to create Traffic Density record"""
    timestamp: Optional[datetime] = Field(default=None, description="Timestamp")

class TrafficDensityResponse(TrafficDensityBase):
    """Schema response cho Traffic Density"""
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True

class VehicleDetectionResult(BaseModel):
    """Schema for vehicle detection results"""
    total_vehicles: int = Field(..., description="Total number of vehicles")
    vehicle_counts: Dict[str, int] = Field(..., description="Count of each vehicle type")
    density_value: float = Field(..., description="Traffic density")
    congestion_status: str = Field(..., description="Traffic congestion status")
    intersection_id: str = Field(..., description="ID of the intersection")
    timestamp: datetime = Field(..., description="Timestamp")

class LiveStreamConfig(BaseModel):
    """Schema for live stream configuration"""
    intersection_id: str = Field(..., description="ID of the intersection")
    youtube_url: str = Field(..., description="YouTube live stream URL")
    enabled: bool = Field(default=True, description="Enable/disable monitoring")
    interval_minutes: int = Field(default=5, description="Data saving interval (minutes)")

class HistogramItem(BaseModel):
    id: int
    intersection_id: str
    vehicle_count: int
    density_value: float
    congestion_status: str
    timestamp: str  

class HistogramResponse(BaseModel):
    data: List[HistogramItem]

# ================= FORECAST SCHEMAS =================

class ForecastItem(BaseModel):
    """Schema cho một forecast item"""
    Road_Name: str = Field(..., description="Tên tuyến đường")
    Forecast_Date: str = Field(..., description="Ngày dự đoán (YYYY-MM-DD)")
    Hour: int = Field(..., ge=0, le=23, description="Giờ (0-23)")
    Predicted_Vehicle_Count: int = Field(..., ge=0, description="Số lượng xe dự đoán")

class DailyTimelineItem(BaseModel):
    """Schema cho một item trong daily timeline"""
    hour: int = Field(..., ge=0, le=23, description="Giờ (0-23)")
    vehicles: Optional[int] = Field(None, description="Số lượng xe (null nếu không có dữ liệu)")
    isPast: bool = Field(..., description="True nếu là dữ liệu quá khứ, False nếu là tương lai")
    isForecast: bool = Field(..., description="True nếu là dự đoán, False nếu là dữ liệu thật")
    isEmpty: bool = Field(..., description="True nếu không có dữ liệu")

class WeeklyTimelineItem(BaseModel):
    """Schema cho một item trong weekly timeline"""
    day: str = Field(..., description="Tên thứ (Mon, Tue, ...)")
    vehicles: Optional[float] = Field(None, description="Trung bình số xe trong ngày")
    isPast: bool = Field(..., description="True nếu là dữ liệu quá khứ, False nếu là forecast")
    isEmpty: bool = Field(..., description="True nếu không có dữ liệu")
    isForecast: bool = Field(False, description="True nếu là dữ liệu dự đoán")

class ForecastResponse(BaseModel):
    """Response schema cho forecast 3 ngày"""
    road: str = Field(..., description="Tên tuyến đường")
    base_date: str = Field(..., description="Ngày cơ sở (YYYY-MM-DD)")
    forecasts: List[ForecastItem] = Field(..., description="Danh sách forecast (72 items = 3 ngày x 24 giờ)")

class DailyTimelineResponse(BaseModel):
    """Response schema cho daily timeline"""
    road: str = Field(..., description="Tên tuyến đường")
    date: str = Field(..., description="Ngày (YYYY-MM-DD)")
    timeline: List[DailyTimelineItem] = Field(..., description="Timeline 24 giờ (0h-23h)")

class WeeklyTimelineResponse(BaseModel):
    """Response schema cho weekly timeline"""
    road: str = Field(..., description="Tên tuyến đường")
    base_date: str = Field(..., description="Ngày cơ sở (YYYY-MM-DD)")
    timeline: List[WeeklyTimelineItem] = Field(..., description="Timeline 7 ngày (-3 đến +3)")

class RoadsResponse(BaseModel):
    """Response schema cho danh sách roads"""
    roads: List[str] = Field(..., description="Danh sách tên tuyến đường")

class DatesResponse(BaseModel):
    """Response schema cho danh sách dates"""
    dates: List[str] = Field(..., description="Danh sách ngày có dữ liệu (YYYY-MM-DD)")

# ================= NEW FORECAST SCHEMAS =================

class WeeklyAverageItem(BaseModel):
    """Schema cho một item trong weekly average"""
    day_of_week: int = Field(..., ge=0, le=6, description="Thứ trong tuần (0=CN, 1=T2, ..., 6=T7)")
    day_name: str = Field(..., description="Tên ngày (tiếng Việt)")
    day_name_en: str = Field(..., description="Tên ngày (tiếng Anh)")
    avg_vehicle_count: float = Field(..., description="Trung bình số lượng xe")
    sample_count: int = Field(..., description="Số lượng mẫu dữ liệu")

class WeeklyAverageResponse(BaseModel):
    """Response schema cho weekly average"""
    intersection_id: str = Field(..., description="ID của intersection")
    weekly_averages: List[WeeklyAverageItem] = Field(..., description="Danh sách trung bình theo ngày trong tuần")
    total_days_with_data: int = Field(..., description="Tổng số ngày có dữ liệu")

class NextDayPredictionResponse(BaseModel):
    """Response schema cho dự đoán ngày tiếp theo"""
    intersection_id: str = Field(..., description="ID của intersection")
    predicted_date: Optional[str] = Field(None, description="Ngày dự đoán (YYYY-MM-DD)")
    predicted_vehicle_count: Optional[float] = Field(None, description="Số lượng xe dự đoán")
    day_of_week: Optional[int] = Field(None, description="Thứ trong tuần")
    day_name: Optional[str] = Field(None, description="Tên ngày")
    based_on_historical: bool = Field(False, description="True nếu dựa trên dữ liệu lịch sử")
    message: Optional[str] = Field(None, description="Thông báo")

class HourlyAverageItem(BaseModel):
    """Schema cho một item trong hourly average"""
    hour: int = Field(..., ge=0, le=23, description="Giờ (0-23)")
    avg_vehicle_count: Optional[float] = Field(None, description="Trung bình số lượng xe (null nếu không có dữ liệu)")
    sample_count: int = Field(0, description="Số lượng mẫu dữ liệu")
    has_data: bool = Field(..., description="True nếu có dữ liệu")

class HourlyAverageResponse(BaseModel):
    """Response schema cho hourly average"""
    intersection_id: str = Field(..., description="ID của intersection")
    date: str = Field(..., description="Ngày (YYYY-MM-DD)")
    hourly_averages: List[HourlyAverageItem] = Field(..., description="Danh sách trung bình theo giờ (0-23h)")
    hours_with_data: int = Field(..., description="Số giờ có dữ liệu")

class NextHourPredictionResponse(BaseModel):
    """Response schema cho dự đoán giờ tiếp theo"""
    intersection_id: str = Field(..., description="ID của intersection")
    predicted_datetime: str = Field(..., description="Thời điểm dự đoán (YYYY-MM-DD HH:00:00)")
    predicted_vehicle_count: Optional[float] = Field(None, description="Số lượng xe dự đoán")
    is_prediction: bool = Field(..., description="True nếu là dự đoán, False nếu là dữ liệu thực tế")
    sample_count: Optional[int] = Field(None, description="Số lượng mẫu (nếu là dữ liệu thực tế)")
    prediction_method: Optional[str] = Field(None, description="Phương pháp dự đoán")
    message: str = Field(..., description="Thông báo")