from datetime import datetime, timedelta
from typing import Any, Dict
import logging

from sqlalchemy import  func, extract
from sqlalchemy.orm import Session

from app.models import TrafficDensity
from .chart_common import ChartCommon

logger = logging.getLogger(__name__)

class MonthlyLineService:
    @classmethod
    def get_monthly_traffic(
        cls,
        db: Session,
        intersection_id_or_group: str,
        year: int,
        month: int,
        include_historical_overlay: bool = True,
        historical_months_back: int = 3,
    ) -> Dict[str, Any]:
        try:
            ids = ChartCommon.resolve_ids(intersection_id_or_group)
            
            # Xác định ngày bắt đầu và kết thúc tháng
            if month == 12:
                next_month = 1
                next_year = year + 1
            else:
                next_month = month + 1
                next_year = year

            month_start = datetime(year, month, 1)
            month_end = datetime(next_year, next_month, 1)

            logger.info(f"Monthly query for {ids} from {month_start} to {month_end}")

            # Lấy dữ liệu hàng ngày trong tháng
            rows = db.query(
                func.date(TrafficDensity.timestamp).label("d"),
                func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
                func.count(TrafficDensity.id).label("samples"),
            ).filter(
                TrafficDensity.intersection_id.in_(ids),
                TrafficDensity.timestamp >= month_start,
                TrafficDensity.timestamp < month_end
            ).group_by("d").order_by("d").all()

            logger.info(f"Found {len(rows)} daily records for the month")

            # Tạo dữ liệu theo tuần
            weeks = []
            current_week_start = month_start
            week_number = 1

            while current_week_start < month_end:
                week_end = min(current_week_start + timedelta(weeks=1), month_end)
                
                # Lấy dữ liệu cho tuần hiện tại
                week_days = []
                current_day = current_week_start
                weekly_sum = 0
                day_count = 0
                valid_days = 0

                while current_day < week_end:
                    date_str = current_day.strftime("%Y-%m-%d")
                    day_data = next((r for r in rows if str(r.d) == date_str), None)
                    
                    if day_data:
                        avg = float(day_data.avg_vehicles or 0)
                        samples = int(day_data.samples or 0)
                        weekly_sum += avg
                        day_count += 1
                        if samples > 0:
                            valid_days += 1
                    else:
                        avg, samples = 0.0, 0
                    
                    week_days.append({
                        "date": date_str,
                        "avg_vehicles": round(avg, 2),
                        "samples": samples,
                    })
                    
                    current_day += timedelta(days=1)

                # Tính trung bình cho cả tuần
                week_avg = round(weekly_sum / day_count, 2) if day_count > 0 else 0.0

                weeks.append({
                    "week": f"Week {week_number}",
                    "start_date": current_week_start.strftime("%Y-%m-%d"),
                    "end_date": (week_end - timedelta(days=1)).strftime("%Y-%m-%d"),
                    "avg_vehicles": week_avg,
                    "days": week_days,
                })

                current_week_start = week_end
                week_number += 1

            # Tính trung bình cả tháng
            monthly_avg = round(
                sum(w["avg_vehicles"] for w in weeks) / len(weeks), 2
            ) if weeks else 0.0

            # Tính xu hướng
            trend = ChartCommon.trend([w["avg_vehicles"] for w in weeks])

            # Thêm dữ liệu lịch sử nếu cần
            historical_overlay = None
            if include_historical_overlay and historical_months_back > 0:
                historical_overlay = cls._get_historical_overlay(
                    db, ids, month_start, historical_months_back
                )

            return {
                "intersection": intersection_id_or_group,
                "year": year,
                "month": month,
                "weeks": weeks,
                "monthly_avg": monthly_avg,
                "trend": trend,
                "historical_overlay": historical_overlay,
            }

        except Exception as e:
            logger.error(f"Error in get_monthly_traffic: {str(e)}", exc_info=True)
            raise

    @classmethod
    def _get_historical_overlay(cls, db, intersection_ids, end_date, months_back):
        """Lấy dữ liệu lịch sử các tuần trong tháng"""
        start_date = end_date - timedelta(days=months_back * 30)
        
        rows = db.query(
            extract("week", TrafficDensity.timestamp).label("week_num"),
            func.avg(TrafficDensity.vehicle_count).label("avg_vehicles"),
            func.count(TrafficDensity.id).label("samples"),
        ).filter(
            TrafficDensity.intersection_id.in_(intersection_ids),
            TrafficDensity.timestamp >= start_date,
            TrafficDensity.timestamp < end_date,
        ).group_by("week_num").order_by("week_num").all()

        # Nhóm theo số thứ tự tuần trong tháng (1-5)
        week_data = {}
        for row in rows:
            week_num = int(row.week_num) % 5 or 5  # Đảm bảo nằm trong khoảng 1-5
            if week_num not in week_data:
                week_data[week_num] = []
            if row.samples > 0:
                week_data[week_num].append(float(row.avg_vehicles or 0))

        # Tính trung bình cho mỗi tuần
        return {
            f"Week {week_num}": round(sum(values) / len(values), 2)
            for week_num, values in week_data.items()
            if values
        }