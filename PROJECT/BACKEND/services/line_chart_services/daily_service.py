from datetime import datetime, timedelta
from typing import Any, Dict
import logging

from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.models import TrafficDensity
from .chart_common import ChartCommon

logger = logging.getLogger(__name__)

class DailyLineService:
    @classmethod
    def get_daily_traffic(
        cls,
        db: Session,
        intersection_id_or_group: str,
        target_date: datetime,
    ) -> Dict[str, Any]:
        try:
            ids = ChartCommon.resolve_ids(intersection_id_or_group)
            day_start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)

            # Debug log
            logger.info(f"Querying daily data for {ids} from {day_start} to {day_end}")

            # Sửa lại query để đảm bảo lấy đúng dữ liệu
            rows = db.query(
                extract("hour", TrafficDensity.timestamp).label("hour"),
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.max(TrafficDensity.vehicle_count).label("max_vehicles"),
                func.min(TrafficDensity.vehicle_count).label("min_vehicles"),
                func.count(TrafficDensity.id).label("samples"),
            ).filter(
                TrafficDensity.intersection_id.in_(ids),
                TrafficDensity.timestamp >= day_start,
                TrafficDensity.timestamp < day_end
            ).group_by("hour").order_by("hour").all()

            logger.info(f"Found {len(rows)} hourly records")

            # Xử lý kết quả
            by_hour = {
                int(r.hour): {
                    "avg_vehicles": float(r.avg_vehicles or 0.0),
                    "max_vehicles": int(r.max_vehicles or 0),
                    "min_vehicles": int(r.min_vehicles or 0),
                    "samples": int(r.samples or 0),
                }
                for r in rows
            }

            # Tạo dữ liệu cho tất cả các giờ trong ngày
            hourly = []
            for h in range(24):
                stats = by_hour.get(h, {})
                hourly.append({
                    "hour": h,
                    "avg_vehicles": round(stats.get("avg_vehicles", 0), 2),
                    "max_vehicles": stats.get("max_vehicles", 0),
                    "min_vehicles": stats.get("min_vehicles", 0),
                    "samples": stats.get("samples", 0),
                    "time_period": ChartCommon.time_period(h),
                    "is_peak": False,
                })

            # Xác định giờ cao điểm (top 3 giờ có avg_vehicles cao nhất)
            hours_with_data = [h for h in hourly if h["samples"] > 0]
            if hours_with_data:
                peak_hours = sorted(
                    hours_with_data,
                    key=lambda x: x["avg_vehicles"],
                    reverse=True
                )[:3]
                peak_hour_values = [h["hour"] for h in peak_hours]
                for h in hourly:
                    if h["hour"] in peak_hour_values:
                        h["is_peak"] = True

            # Tính trung bình theo khoảng thời gian trong ngày
            period_avgs = {}
            for period in ["morning", "midday", "afternoon", "evening", "night"]:
                period_hours = [h for h in hourly if h["time_period"] == period and h["samples"] > 0]
                if period_hours:
                    period_avgs[period] = round(
                        sum(h["avg_vehicles"] for h in period_hours) / len(period_hours),
                        2
                    )
                else:
                    period_avgs[period] = 0.0

            return {
                "intersection": intersection_id_or_group,
                "date": day_start.strftime("%Y-%m-%d"),
                "hourly": hourly,
                "period_avgs": period_avgs,
                "peak_hours": [h["hour"] for h in hourly if h["is_peak"]],
            }

        except Exception as e:
            logger.error(f"Error in get_daily_traffic: {str(e)}", exc_info=True)
            raise