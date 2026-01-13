from datetime import datetime, timedelta
from typing import Any, Dict
import logging

from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.models import TrafficDensity
from .chart_common import ChartCommon

logger = logging.getLogger(__name__)

class WeeklyLineService:
    @classmethod
    def get_weekly_traffic(
        cls,
        db: Session,
        intersection_id_or_group: str,
        week_start: datetime,
        include_historical_profile: bool = True,
        historical_months_back: int = 3,
    ) -> Dict[str, Any]:
        try:
            ids = ChartCommon.resolve_ids(intersection_id_or_group)
            start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
            end = start + timedelta(days=7)  # exclusive

            logger.info(f"Weekly query for {ids} from {start} to {end}")

            # Lấy dữ liệu hàng ngày trong tuần
            rows = db.query(
                func.date(TrafficDensity.timestamp).label("d"),
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.count(TrafficDensity.id).label("samples"),
            ).filter(
                TrafficDensity.intersection_id.in_(ids),
                TrafficDensity.timestamp >= start,
                TrafficDensity.timestamp < end
            ).group_by("d").order_by("d").all()

            logger.info(f"Found {len(rows)} daily records")

            # Tạo dữ liệu cho tất cả các ngày trong tuần
            daily = []
            for i in range(7):
                current_date = start + timedelta(days=i)
                date_str = current_date.strftime("%Y-%m-%d")
                
                # Tìm dữ liệu tương ứng với ngày hiện tại
                day_data = next((r for r in rows if str(r.d) == date_str), None)
                
                if day_data:
                    avg = float(day_data.avg_vehicles or 0)
                    samples = int(day_data.samples or 0)
                else:
                    avg, samples = 0.0, 0
                
                daily.append({
                    "date": date_str,
                    "day_name": current_date.strftime("%A"),
                    "is_weekend": current_date.weekday() >= 5,
                    "avg_vehicles": round(avg, 2) if samples > 0 else 0.0,
                    "samples": samples,
                })

            # Tính toán thống kê
            weekdays = [d for d in daily if not d["is_weekend"]]
            weekends = [d for d in daily if d["is_weekend"]]
            
            stats = {
                "weekday_avg": round(
                    sum(d["avg_vehicles"] for d in weekdays) / len(weekdays), 2
                ) if weekdays else 0.0,
                "weekend_avg": round(
                    sum(d["avg_vehicles"] for d in weekends) / len(weekends), 2
                ) if weekends else 0.0,
                "weekly_avg": round(
                    sum(d["avg_vehicles"] for d in daily) / len(daily), 2
                ) if daily else 0.0,
                "busiest_day": max(daily, key=lambda x: x["avg_vehicles"]) if daily and any(d["samples"] > 0 for d in daily) else None,
            }

            # Thêm xử lý historical profile nếu cần
            historical_profile = None
            if include_historical_profile and historical_months_back > 0:
                historical_profile = cls._get_historical_profile(
                    db, ids, start, historical_months_back
                )

            return {
                "intersection": intersection_id_or_group,
                "start_date": start.strftime("%Y-%m-%d"),
                "end_date": (end - timedelta(seconds=1)).strftime("%Y-%m-%d"),
                "daily": daily,
                "stats": stats,
                "historical_weekday_avg": historical_profile,
            }

        except Exception as e:
            logger.error(f"Error in get_weekly_traffic: {str(e)}", exc_info=True)
            raise

    @classmethod
    def _get_historical_profile(cls, db, intersection_ids, end_date, months_back):
        """Lấy dữ liệu lịch sử các ngày trong tuần"""
        start_date = end_date - timedelta(days=months_back * 30)
        
        rows = db.query(
            extract("dow", TrafficDensity.timestamp).label("dow"),
            func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
            func.count(TrafficDensity.id).label("samples"),
        ).filter(
            TrafficDensity.intersection_id.in_(intersection_ids),
            TrafficDensity.timestamp >= start_date,
            TrafficDensity.timestamp < end_date,
        ).group_by("dow").order_by("dow").all()

        # Chuyển đổi kết quả thành dict với tên ngày
        day_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        profile = {}
        for row in rows:
            day_name = day_names[int(row.dow)]
            profile[day_name] = round(float(row.avg_vehicles or 0), 2)

        return profile