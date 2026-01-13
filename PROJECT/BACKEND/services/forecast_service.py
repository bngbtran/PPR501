"""
Forecast Service
================
Service để tính toán và dự đoán giao thông
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, distinct, text
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging

from app.models import TrafficDensity

logger = logging.getLogger(__name__)


class ForecastService:
    """Service để tính toán và dự đoán giao thông"""
    
    @staticmethod
    def get_unique_roads(db: Session) -> List[str]:
        """
        Lấy danh sách tất cả các intersection_id duy nhất
        
        Returns:
            List[str]: Danh sách intersection_id
        """
        try:
            result = db.query(distinct(TrafficDensity.intersection_id)).filter(
                TrafficDensity.intersection_id.isnot(None)
            ).all()
            return [row[0] for row in result if row[0]]
        except Exception as e:
            logger.error(f"Error getting unique roads: {str(e)}")
            return []
    
    @staticmethod
    def get_available_dates(db: Session) -> List[str]:
        """
        Lấy danh sách các ngày có dữ liệu
        
        Returns:
            List[str]: Danh sách ngày (YYYY-MM-DD)
        """
        try:
            result = db.query(
                func.date(TrafficDensity.timestamp).label("date")
            ).distinct().order_by("date").all()
            return [row[0].strftime("%Y-%m-%d") for row in result if row[0]]
        except Exception as e:
            logger.error(f"Error getting available dates: {str(e)}")
            return []
    
    @staticmethod
    def get_weekly_average_by_day_of_week(
        db: Session, 
        intersection_id: str
    ) -> Dict[str, Any]:
        """
        Tính trung bình vehicle_count theo ngày trong tuần (Thứ 2-7, CN)
        Chỉ hiển thị các ngày có đủ dữ liệu
        
        Args:
            db: Database session
            intersection_id: ID của intersection
            
        Returns:
            Dict chứa dữ liệu trung bình theo ngày trong tuần
        """
        try:
            # Lấy dữ liệu trung bình theo ngày trong tuần (0=CN, 1=T2, ..., 6=T7)
            rows = db.query(
                extract("dow", TrafficDensity.timestamp).label("day_of_week"),
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.count(TrafficDensity.id).label("sample_count")
            ).filter(
                TrafficDensity.intersection_id == intersection_id
            ).group_by("day_of_week").order_by("day_of_week").all()
            
            # Tên các ngày trong tuần (theo PostgreSQL: 0=CN, 1=T2, ..., 6=T7)
            day_names = ["Chủ Nhật", "Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7"]
            day_names_en = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
            
            weekly_data = []
            for row in rows:
                dow = int(row.day_of_week)
                if row.sample_count > 0:  # Chỉ hiển thị nếu có dữ liệu
                    weekly_data.append({
                        "day_of_week": dow,
                        "day_name": day_names[dow],
                        "day_name_en": day_names_en[dow],
                        "avg_vehicle_count": round(float(row.avg_vehicles or 0), 2),
                        "sample_count": int(row.sample_count)
                    })
            
            return {
                "intersection_id": intersection_id,
                "weekly_averages": weekly_data,
                "total_days_with_data": len(weekly_data)
            }
        except Exception as e:
            logger.error(f"Error getting weekly average: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def predict_next_day(
        db: Session,
        intersection_id: str
    ) -> Dict[str, Any]:
        """
        Dự đoán vehicle_count cho ngày tiếp theo dựa trên trung bình theo ngày trong tuần
        
        Args:
            db: Database session
            intersection_id: ID của intersection
            
        Returns:
            Dict chứa dự đoán cho ngày tiếp theo
        """
        try:
            # Lấy dữ liệu trung bình theo ngày trong tuần
            weekly_avg = ForecastService.get_weekly_average_by_day_of_week(db, intersection_id)
            
            if not weekly_avg["weekly_averages"]:
                return {
                    "intersection_id": intersection_id,
                    "predicted_date": None,
                    "predicted_vehicle_count": None,
                    "day_of_week": None,
                    "day_name": None,
                    "message": "Không có đủ dữ liệu để dự đoán"
                }
            
            # Xác định ngày tiếp theo
            tomorrow = datetime.now() + timedelta(days=1)
            tomorrow_dow = tomorrow.weekday()  # 0=Monday, 6=Sunday (Python)
            # Chuyển sang PostgreSQL format: 0=Sunday, 1=Monday, ..., 6=Saturday
            pg_dow = (tomorrow_dow + 1) % 7
            
            # Tìm trung bình cho ngày tiếp theo
            day_names = ["Chủ Nhật", "Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7"]
            predicted_avg = None
            
            for day_data in weekly_avg["weekly_averages"]:
                if day_data["day_of_week"] == pg_dow:
                    predicted_avg = day_data["avg_vehicle_count"]
                    break
            
            if predicted_avg is None:
                # Nếu không có dữ liệu cho ngày đó, lấy trung bình của tất cả các ngày
                all_avgs = [d["avg_vehicle_count"] for d in weekly_avg["weekly_averages"]]
                predicted_avg = round(sum(all_avgs) / len(all_avgs), 2) if all_avgs else None
            
            return {
                "intersection_id": intersection_id,
                "predicted_date": tomorrow.strftime("%Y-%m-%d"),
                "predicted_vehicle_count": round(predicted_avg, 2) if predicted_avg else None,
                "day_of_week": pg_dow,
                "day_name": day_names[pg_dow],
                "based_on_historical": predicted_avg is not None
            }
        except Exception as e:
            logger.error(f"Error predicting next day: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def get_hourly_average_for_day(
        db: Session,
        intersection_id: str,
        target_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Tính trung bình vehicle_count theo giờ trong ngày (0-23h)
        
        Args:
            db: Database session
            intersection_id: ID của intersection
            target_date: Ngày cần lấy dữ liệu (mặc định: hôm nay)
            
        Returns:
            Dict chứa dữ liệu trung bình theo giờ
        """
        try:
            if target_date is None:
                target_date = datetime.now()
            
            day_start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            # Lấy dữ liệu trung bình theo giờ
            rows = db.query(
                extract("hour", TrafficDensity.timestamp).label("hour"),
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.count(TrafficDensity.id).label("sample_count")
            ).filter(
                TrafficDensity.intersection_id == intersection_id,
                TrafficDensity.timestamp >= day_start,
                TrafficDensity.timestamp < day_end
            ).group_by("hour").order_by("hour").all()
            
            # Tạo dict cho tất cả các giờ (0-23)
            hourly_data = {}
            for hour in range(24):
                hourly_data[hour] = {
                    "hour": hour,
                    "avg_vehicle_count": None,
                    "sample_count": 0,
                    "has_data": False
                }
            
            # Cập nhật dữ liệu từ database
            for row in rows:
                hour = int(row.hour)
                if row.sample_count > 0:
                    hourly_data[hour] = {
                        "hour": hour,
                        "avg_vehicle_count": round(float(row.avg_vehicles or 0), 2),
                        "sample_count": int(row.sample_count),
                        "has_data": True
                    }
            
            # Chuyển thành list
            hourly_list = [hourly_data[h] for h in range(24)]
            
            return {
                "intersection_id": intersection_id,
                "date": target_date.strftime("%Y-%m-%d"),
                "hourly_averages": hourly_list,
                "hours_with_data": sum(1 for h in hourly_list if h["has_data"])
            }
        except Exception as e:
            logger.error(f"Error getting hourly average: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def predict_next_hour(
        db: Session,
        intersection_id: str,
        target_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Dự đoán vehicle_count cho giờ tiếp theo nếu database không có data
        
        Args:
            db: Database session
            intersection_id: ID của intersection
            target_date: Ngày cần dự đoán (mặc định: hôm nay)
            
        Returns:
            Dict chứa dự đoán cho giờ tiếp theo
        """
        try:
            if target_date is None:
                target_date = datetime.now()
            
            next_hour = target_date + timedelta(hours=1)
            next_hour_start = next_hour.replace(minute=0, second=0, microsecond=0)
            next_hour_end = next_hour_start + timedelta(hours=1)
            
            # Kiểm tra xem đã có dữ liệu cho giờ tiếp theo chưa
            existing_data = db.query(
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.count(TrafficDensity.id).label("sample_count")
            ).filter(
                TrafficDensity.intersection_id == intersection_id,
                TrafficDensity.timestamp >= next_hour_start,
                TrafficDensity.timestamp < next_hour_end
            ).first()
            
            # Nếu đã có dữ liệu, trả về dữ liệu thực tế
            if existing_data and existing_data.sample_count > 0:
                return {
                    "intersection_id": intersection_id,
                    "predicted_datetime": next_hour_start.strftime("%Y-%m-%d %H:00:00"),
                    "predicted_vehicle_count": round(float(existing_data.avg_vehicles or 0), 2),
                    "is_prediction": False,
                    "sample_count": int(existing_data.sample_count),
                    "message": "Dữ liệu thực tế đã có sẵn"
                }
            
            # Nếu chưa có dữ liệu, dự đoán dựa trên:
            # 1. Trung bình của cùng giờ đó trong các ngày trước
            # 2. Hoặc trung bình của giờ hiện tại
            
            current_hour = target_date.hour
            
            # Lấy trung bình của cùng giờ đó trong lịch sử (cùng giờ, khác ngày)
            historical_avg = db.query(
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.count(TrafficDensity.id).label("sample_count")
            ).filter(
                TrafficDensity.intersection_id == intersection_id,
                extract("hour", TrafficDensity.timestamp) == next_hour.hour,
                TrafficDensity.timestamp < next_hour_start  # Chỉ lấy dữ liệu quá khứ
            ).first()
            
            if historical_avg and historical_avg.sample_count > 0:
                predicted_count = round(float(historical_avg.avg_vehicles or 0), 2)
                method = "historical_same_hour"
            else:
                # Nếu không có dữ liệu lịch sử cho giờ đó, lấy trung bình của giờ hiện tại
                current_hour_avg = db.query(
                    func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                    func.count(TrafficDensity.id).label("sample_count")
                ).filter(
                    TrafficDensity.intersection_id == intersection_id,
                    extract("hour", TrafficDensity.timestamp) == current_hour,
                    TrafficDensity.timestamp >= target_date.replace(hour=0, minute=0, second=0, microsecond=0),
                    TrafficDensity.timestamp < next_hour_start
                ).first()
                
                if current_hour_avg and current_hour_avg.sample_count > 0:
                    predicted_count = round(float(current_hour_avg.avg_vehicles or 0), 2)
                    method = "current_hour_average"
                else:
                    # Nếu vẫn không có, lấy trung bình tổng thể
                    overall_avg = db.query(
                        func.avg(TrafficDensity.vehicle_count).label("avg_vehicles")
                    ).filter(
                        TrafficDensity.intersection_id == intersection_id
                    ).first()
                    
                    predicted_count = round(float(overall_avg.avg_vehicles or 0), 2) if overall_avg and overall_avg.avg_vehicles else None
                    method = "overall_average"
            
            return {
                "intersection_id": intersection_id,
                "predicted_datetime": next_hour_start.strftime("%Y-%m-%d %H:00:00"),
                "predicted_vehicle_count": predicted_count,
                "is_prediction": True,
                "prediction_method": method,
                "message": "Dự đoán dựa trên dữ liệu lịch sử"
            }
        except Exception as e:
            logger.error(f"Error predicting next hour: {str(e)}", exc_info=True)
            raise
    
    # Các phương thức cũ để tương thích với code hiện tại
    @staticmethod
    def generate_forecast_for_next_3_days(
        db: Session,
        road: str,
        base_date: datetime
    ) -> List[Dict[str, Any]]:
        """Generate forecast cho 3 ngày tiếp theo (tương thích với code cũ)"""
        # TODO: Implement nếu cần
        return []
    
    @staticmethod
    def generate_daily_timeline(
        db: Session,
        road: str,
        target_date: datetime,
        forecasts: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate daily timeline (0h-23h) với phân biệt past/future và forecast
        
        Args:
            db: Database session
            road: ID của intersection
            target_date: Ngày cần tạo timeline
            forecasts: Danh sách forecast (có thể rỗng)
            
        Returns:
            List[Dict] - Timeline 24 giờ với isPast và isForecast
        """
        try:
            now = datetime.now()
            day_start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            # Lấy dữ liệu thực tế từ database cho ngày này
            rows = db.query(
                extract("hour", TrafficDensity.timestamp).label("hour"),
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.count(TrafficDensity.id).label("sample_count")
            ).filter(
                TrafficDensity.intersection_id == road,
                TrafficDensity.timestamp >= day_start,
                TrafficDensity.timestamp < day_end
            ).group_by("hour").order_by("hour").all()
            
            # Tạo dict cho dữ liệu thực tế
            actual_data = {}
            for row in rows:
                hour = int(row.hour)
                if row.sample_count > 0:
                    actual_data[hour] = {
                        "vehicles": round(float(row.avg_vehicles or 0)),
                        "sample_count": int(row.sample_count)
                    }
            
            # Tạo timeline cho 24 giờ
            timeline = []
            for hour in range(24):
                hour_datetime = day_start + timedelta(hours=hour)
                is_past = hour_datetime < now
                
                # Kiểm tra xem có dữ liệu thực tế không
                if hour in actual_data:
                    # Có dữ liệu thực tế
                    timeline.append({
                        "hour": hour,
                        "vehicles": actual_data[hour]["vehicles"],
                        "isPast": is_past,
                        "isForecast": False,  # Dữ liệu thật
                        "isEmpty": False
                    })
                else:
                    # Không có dữ liệu thực tế
                    if is_past:
                        # Quá khứ nhưng không có dữ liệu
                        timeline.append({
                            "hour": hour,
                            "vehicles": None,
                            "isPast": True,
                            "isForecast": False,
                            "isEmpty": True
                        })
                    else:
                        # Tương lai - cần dự đoán
                        # Tìm forecast từ forecasts list nếu có
                        predicted_vehicles = None
                        if forecasts:
                            for forecast in forecasts:
                                forecast_date = datetime.strptime(forecast.get("Forecast_Date", ""), "%Y-%m-%d")
                                if forecast_date.date() == target_date.date() and forecast.get("Hour") == hour:
                                    predicted_vehicles = forecast.get("Predicted_Vehicle_Count")
                                    break
                        
                        # Nếu không có trong forecasts, dự đoán dựa trên lịch sử
                        if predicted_vehicles is None:
                            # Lấy trung bình của cùng giờ đó trong lịch sử
                            historical_avg = db.query(
                                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                                func.count(TrafficDensity.id).label("sample_count")
                            ).filter(
                                TrafficDensity.intersection_id == road,
                                extract("hour", TrafficDensity.timestamp) == hour,
                                TrafficDensity.timestamp < now  # Chỉ lấy dữ liệu quá khứ
                            ).first()
                            
                            if historical_avg and historical_avg.sample_count > 0:
                                predicted_vehicles = round(float(historical_avg.avg_vehicles or 0))
                        
                        timeline.append({
                            "hour": hour,
                            "vehicles": predicted_vehicles,
                            "isPast": False,
                            "isForecast": True,  # Dự đoán
                            "isEmpty": predicted_vehicles is None
                        })
            
            return timeline
        except Exception as e:
            logger.error(f"Error generating daily timeline: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def generate_weekly_timeline(
        db: Session,
        road: str,
        base_date: datetime,
        forecasts: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate weekly timeline (7 ngày: -3 đến +3 từ base_date) với phân biệt past/future
        
        Args:
            db: Database session
            road: ID của intersection
            base_date: Ngày cơ sở
            forecasts: Danh sách forecast (có thể rỗng)
            
        Returns:
            List[Dict] - Timeline 7 ngày với isPast và isEmpty
        """
        try:
            now = datetime.now()
            now_date = now.date()
            
            # Tên các ngày trong tuần (theo Python weekday: 0=Monday, 6=Sunday)
            day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            
            # Tính toán 7 ngày: -3 đến +3 từ base_date
            timeline = []
            for offset in range(-3, 4):
                target_date = (base_date + timedelta(days=offset)).date()
                target_datetime = datetime.combine(target_date, datetime.min.time())
                
                # Xác định isPast
                is_past = target_date < now_date
                
                # Lấy dữ liệu thực tế từ database cho ngày này
                day_start = target_datetime.replace(hour=0, minute=0, second=0, microsecond=0)
                day_end = day_start + timedelta(days=1)
                
                actual_data = db.query(
                    func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                    func.count(TrafficDensity.id).label("sample_count")
                ).filter(
                    TrafficDensity.intersection_id == road,
                    TrafficDensity.timestamp >= day_start,
                    TrafficDensity.timestamp < day_end
                ).first()
                
                # Tên ngày trong tuần
                day_of_week = target_date.weekday()  # 0=Monday, 6=Sunday
                day_name = day_names[day_of_week]
                
                if actual_data and actual_data.sample_count > 0:
                    # Có dữ liệu thực tế
                    timeline.append({
                        "day": day_name,
                        "vehicles": round(float(actual_data.avg_vehicles or 0), 2),
                        "isPast": is_past,
                        "isForecast": False,  # Dữ liệu thật
                        "isEmpty": False
                    })
                else:
                    # Không có dữ liệu thực tế
                    if is_past:
                        # Quá khứ nhưng không có dữ liệu
                        timeline.append({
                            "day": day_name,
                            "vehicles": None,
                            "isPast": True,
                            "isForecast": False,
                            "isEmpty": True
                        })
                    else:
                        # Tương lai - cần dự đoán
                        # Tìm forecast từ forecasts list nếu có
                        predicted_vehicles = None
                        if forecasts:
                            day_forecasts = [
                                f.get("Predicted_Vehicle_Count", 0)
                                for f in forecasts
                                if datetime.strptime(f.get("Forecast_Date", ""), "%Y-%m-%d").date() == target_date
                            ]
                            if day_forecasts:
                                predicted_vehicles = sum(day_forecasts) / len(day_forecasts)
                        
                        # Nếu không có trong forecasts, dự đoán dựa trên weekly average
                        if predicted_vehicles is None:
                            # Lấy trung bình theo ngày trong tuần từ lịch sử
                            weekly_avg = ForecastService.get_weekly_average_by_day_of_week(db, road)
                            
                            # Tìm trung bình cho ngày này trong tuần
                            # PostgreSQL: 0=CN, 1=T2, ..., 6=T7
                            # Python: 0=T2, 1=T3, ..., 6=CN
                            pg_dow = (day_of_week + 1) % 7  # Chuyển từ Python weekday sang PostgreSQL
                            
                            for day_data in weekly_avg.get("weekly_averages", []):
                                if day_data.get("day_of_week") == pg_dow:
                                    predicted_vehicles = day_data.get("avg_vehicle_count")
                                    break
                            
                            # Nếu vẫn không có, lấy trung bình chung của tất cả các ngày
                            if predicted_vehicles is None:
                                all_avgs = [d.get("avg_vehicle_count") for d in weekly_avg.get("weekly_averages", [])]
                                if all_avgs:
                                    predicted_vehicles = sum(all_avgs) / len(all_avgs)
                        
                        timeline.append({
                            "day": day_name,
                            "vehicles": round(predicted_vehicles, 2) if predicted_vehicles is not None else None,
                            "isPast": False,
                            "isForecast": True,  # Dự đoán
                            "isEmpty": predicted_vehicles is None
                        })
            
            return timeline
        except Exception as e:
            logger.error(f"Error generating weekly timeline: {str(e)}", exc_info=True)
            raise
