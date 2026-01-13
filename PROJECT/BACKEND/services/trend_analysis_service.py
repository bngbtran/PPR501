from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
import logging
import pandas as pd

from app.models import TrafficDensity


logger = logging.getLogger(__name__)

class TrendAnalysisService:
    """
    Service for analyzing traffic trends over weekly and monthly periods.
    """
    
    @classmethod
    def _resample_data(
        cls, 
        timestamps: List[datetime], 
        values: List[float], 
        freq: str = '1W'  # '1W' for week, '1M' for month
    ) -> Tuple[List[str], List[float]]:
        """
        Resample time series data to the specified frequency.
        
        Args:
            timestamps: List of datetime objects
            values: List of corresponding values
            freq: Pandas frequency string ('1W', '1M', etc.)
            
        Returns:
            Tuple of (periods, resampled_values)
        """
        try:
            # Create DataFrame from the data
            df = pd.DataFrame({
                'timestamp': pd.to_datetime(timestamps),
                'value': values
            })
            
            # Set timestamp as index
            df = df.set_index('timestamp')
            
            # Resample and calculate mean
            resampled = df.resample(freq).mean().dropna()
            
            # Format periods
            if freq == '1W':
                periods = resampled.index.strftime('%Y-W%U').tolist()
            elif freq == '1M':
                periods = resampled.index.strftime('%m-%Y').tolist()
            else:
                periods = resampled.index.strftime('%Y-%m-%d').tolist()
            
            return periods, resampled['value'].tolist()
            
        except Exception as e:
            logger.error(f"Error in resampling data: {str(e)}", exc_info=True)
            return [], []
    
    @classmethod
    def get_weekly_trend_analysis(
        cls,
        db: Session,
        intersection_id: str,
        weeks_back: int = 12,  # This will be used as a fallback if no data is found
    ) -> Dict[str, Any]:
        """
        Analyze weekly traffic trends for the specified intersection with resampling.
        
        Args:
            db: Database session
            intersection_id: ID of the intersection to analyze
            weeks_back: Number of weeks of historical data to include (fallback if no data)
            
        Returns:
            Dict containing weekly trend analysis with resampled data
        """
        try:
            # First, get the actual date range from the database
            date_range = db.query(
                func.min(TrafficDensity.timestamp).label('min_date'),
                func.max(TrafficDensity.timestamp).label('max_date')
            ).filter(
                TrafficDensity.intersection_id == intersection_id
            ).first()
            
            if not date_range or not date_range[0] or not date_range[1]:
                # Fallback to default date range if no data found
                end_date = datetime.utcnow()
                start_date = end_date - timedelta(weeks=weeks_back)
            else:
                start_date, end_date = date_range
            
            # Get raw data for resampling
            raw_data = db.query(
                TrafficDensity.timestamp,
                TrafficDensity.vehicle_count
            ).filter(
                TrafficDensity.intersection_id == intersection_id,
                TrafficDensity.timestamp >= start_date,
                TrafficDensity.timestamp <= end_date
            ).order_by('timestamp').all()

            if not raw_data:
                return {
                    "status": "success",
                    "intersection_id": intersection_id,
                    "time_period": {
                        "start": start_date.isoformat() if hasattr(start_date, 'isoformat') else None,
                        "end": end_date.isoformat() if hasattr(end_date, 'isoformat') else None,
                        "weeks_analyzed": 0
                    },
                    "data": {
                        "weeks": [],
                        "average_vehicles": [],
                        "trend": "no_data",
                        "trend_percentage": None,
                        "peak_week": {"week": None, "value": None},
                        "trough_week": {"week": None, "value": None}
                    }
                }
            
            # Extract timestamps and values for resampling
            timestamps = [row.timestamp for row in raw_data]
            values = [float(row.vehicle_count) for row in raw_data]
            
            # Apply resampling
            weeks, avg_vehicles = cls._resample_data(timestamps, values, freq='1W')
            
            if not weeks:
                return {
                    "status": "success",
                    "intersection_id": intersection_id,
                    "time_period": {
                        "start": start_date.isoformat() if hasattr(start_date, 'isoformat') else None,
                        "end": end_date.isoformat() if hasattr(end_date, 'isoformat') else None,
                        "weeks_analyzed": 0
                    },
                    "data": {
                        "weeks": [],
                        "average_vehicles": [],
                        "trend": "no_data",
                        "trend_percentage": None,
                        "peak_week": {"week": None, "value": None},
                        "trough_week": {"week": None, "value": None}
                    }
                }
            
            # Calculate trend and statistics
            trend = cls._calculate_trend(avg_vehicles)
            trend_pct = cls.calculate_trend_percentage(avg_vehicles)
            
            # Find peak and trough weeks
            peak_week = cls._find_peak_week(weeks, avg_vehicles)
            trough_week = cls._find_trough_week(weeks, avg_vehicles)

            return {
                "status": "success",
                "intersection_id": intersection_id,
                "time_period": {
                    "start": start_date.isoformat() if hasattr(start_date, 'isoformat') else None,
                    "end": end_date.isoformat() if hasattr(end_date, 'isoformat') else None,
                    "weeks_analyzed": len(weeks)
                },
                "data": {
                    "weeks": weeks,
                    "average_vehicles": avg_vehicles,
                    "trend": trend,
                    "trend_percentage": trend_pct,
                    "peak_week": peak_week,
                    "trough_week": trough_week
                }
            }
            
        except Exception as e:
            logger.error(f"Error in weekly trend analysis: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'message': f'Failed to analyze weekly trends: {str(e)}'
            }
    
    @classmethod
    def get_monthly_trend_analysis(
        cls,
        db: Session,
        intersection_id: str,
        months_back: int = 12,  # This will be used as a fallback if no data is found
    ) -> Dict[str, Any]:
        """
        Analyze monthly traffic trends for the specified intersection.
        
        Args:
            db: Database session
            intersection_id: ID of the intersection to analyze
            months_back: Number of months of historical data to include (fallback if no data)
            
        Returns:
            Dict containing monthly trend analysis
        """
        try:
            # First, get the actual date range from the database
            date_range = db.query(
                func.min(TrafficDensity.timestamp).label('min_date'),
                func.max(TrafficDensity.timestamp).label('max_date')
            ).filter(
                TrafficDensity.intersection_id == intersection_id
            ).first()
            
            if not date_range or not date_range[0] or not date_range[1]:
                # Fallback to default date range if no data found
                end_date = datetime.utcnow()
                start_date = end_date - timedelta(days=months_back*30)  # Approximate months to days
            else:
                start_date, end_date = date_range
            
            # Get monthly aggregated data
            monthly_data = db.query(
                extract('year', TrafficDensity.timestamp).label('year'),
                extract('month', TrafficDensity.timestamp).label('month'),
                func.avg(TrafficDensity.vehicle_count).label('avg_vehicles'),
                func.count(TrafficDensity.id).label('sample_count')
            ).filter(
                TrafficDensity.intersection_id == intersection_id,
                TrafficDensity.timestamp >= start_date,
                TrafficDensity.timestamp <= end_date
            ).group_by(
                'year', 'month'
            ).order_by(
                'year', 'month'
            ).all()

            if not monthly_data:
                return {
                    "status": "success",
                    "intersection_id": intersection_id,
                    "time_period": {
                        "start": start_date.isoformat() if hasattr(start_date, 'isoformat') else None,
                        "end": end_date.isoformat() if hasattr(end_date, 'isoformat') else None,
                        "months_analyzed": 0
                    },
                    "data": {
                        "months": [],
                        "average_vehicles": [],
                        "trend": "no_data",
                        "trend_percentage": None,
                        "peak_month": {"month": None, "value": None},
                        "trough_month": {"month": None, "value": None},
                        "monthly_comparison": {
                            "current_vs_previous": None,
                            "current_vs_last_year": None
                        }
                    }
                }

            # Process the data
            months = [f"{int(row.month):02d}-{int(row.year)}" for row in monthly_data]
            avg_vehicles = [float(row.avg_vehicles) for row in monthly_data]
            
            # Calculate trend
            trend = cls._calculate_trend(avg_vehicles)
            
            # Calculate trend percentage
            trend_pct = cls.calculate_trend_percentage(avg_vehicles)
            
            # Find peak and trough months
            if avg_vehicles:
                max_idx = avg_vehicles.index(max(avg_vehicles))
                min_idx = avg_vehicles.index(min(avg_vehicles))
                
                peak_month = {"month": months[max_idx], "value": avg_vehicles[max_idx]}
                trough_month = {"month": months[min_idx], "value": avg_vehicles[min_idx]}
            else:
                peak_month = {"month": None, "value": None}
                trough_month = {"month": None, "value": None}

            # Calculate month-over-month and year-over-year comparisons
            monthly_comparison = cls._compare_months(months, avg_vehicles)

            return {
                "status": "success",
                "intersection_id": intersection_id,
                "time_period": {
                    "start": start_date.isoformat() if hasattr(start_date, 'isoformat') else None,
                    "end": end_date.isoformat() if hasattr(end_date, 'isoformat') else None,
                    "months_analyzed": len(months)
                },
                "data": {
                    "months": months,
                    "average_vehicles": avg_vehicles,
                    "trend": trend,
                    "trend_percentage": trend_pct,
                    "peak_month": peak_month,
                    "trough_month": trough_month,
                    "monthly_comparison": monthly_comparison
                }
            }
            
        except Exception as e:
            logger.error(f"Error in monthly trend analysis: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'message': f'Failed to analyze monthly trends: {str(e)}'
            }
    
    @staticmethod
    def _calculate_trend(values: List[float]) -> str:
        """Calculate the trend direction based on a list of values."""
        if len(values) < 2:
            return "insufficient_data"
            
        # Simple linear regression to determine trend
        n = len(values)
        x = list(range(n))
        x_sum = sum(x)
        y_sum = sum(values)
        xy_sum = sum(x[i] * values[i] for i in range(n))
        x_sq_sum = sum(i**2 for i in x)
        
        try:
            slope = (n * xy_sum - x_sum * y_sum) / (n * x_sq_sum - x_sum**2)
        except ZeroDivisionError:
            return "stable"
            
        if slope > 0.1:
            return "increasing"
        elif slope < -0.1:
            return "decreasing"
        else:
            return "stable"
    
    @staticmethod
    def _find_peak_week(weeks: List[str], values: List[float]) -> Dict[str, any]:
        """Find the week with the highest traffic."""
        if not values:
            return {"week": None, "value": None}
            
        max_idx = values.index(max(values))
        return {
            "week": weeks[max_idx],
            "value": values[max_idx]
        }
    
    @staticmethod
    def _find_trough_week(weeks: List[str], values: List[float]) -> Dict[str, any]:
        """Find the week with the lowest traffic."""
        if not values:
            return {"week": None, "value": None}
            
        min_idx = values.index(min(values))
        return {
            "week": weeks[min_idx],
            "value": values[min_idx]
        }
    
    @staticmethod
    def _find_peak_month(months: List[str], values: List[float]) -> Dict[str, any]:
        """Find the month with the highest traffic."""
        if not values:
            return {"month": None, "value": None}
            
        max_idx = values.index(max(values))
        return {
            "month": months[max_idx],
            "value": values[max_idx]
        }
    
    @staticmethod
    def _find_trough_month(months: List[str], values: List[float]) -> Dict[str, any]:
        """Find the month with the lowest traffic."""
        if not values:
            return {"month": None, "value": None}
            
        min_idx = values.index(min(values))
        return {
            "month": months[min_idx],
            "value": values[min_idx]
        }
    
    @staticmethod
    def _compare_months(months: List[str], values: List[float]) -> Dict[str, any]:
        """Compare current month with previous month and same month last year."""
        if len(months) < 2:
            return {
                "current_vs_previous": None,
                "current_vs_last_year": None
            }
            
        current = values[-1] if values else 0
        previous = values[-2] if len(values) > 1 else 0
        
        # Calculate percentage change from previous month
        if previous > 0:
            monthly_change_pct = ((current - previous) / previous) * 100
        else:
            monthly_change_pct = None
        
        # Try to find same month last year
        if len(months) >= 13:  # Need at least 13 months for year-over-year comparison
            current_month = months[-1].split('-')[0]  # Get MM part of MM-YYYY
            last_year_months = [
                (i, m) for i, m in enumerate(months[:-1]) 
                if m.startswith(f"{current_month}-")
            ]
            
            if last_year_months:
                last_year_idx = last_year_months[0][0]
                last_year_value = values[last_year_idx]
                
                if last_year_value > 0:
                    yoy_change_pct = ((current - last_year_value) / last_year_value) * 100
                else:
                    yoy_change_pct = None
            else:
                yoy_change_pct = None
        else:
            yoy_change_pct = None
        
        return {
            "current_vs_previous": {
                "change_pct": round(monthly_change_pct, 2) if monthly_change_pct is not None else None,
                "direction": "up" if monthly_change_pct and monthly_change_pct > 0 else 
                             ("down" if monthly_change_pct and monthly_change_pct < 0 else "stable")
            },
            "current_vs_last_year": {
                "change_pct": round(yoy_change_pct, 2) if yoy_change_pct is not None else None,
                "direction": "up" if yoy_change_pct and yoy_change_pct > 0 else 
                             ("down" if yoy_change_pct and yoy_change_pct < 0 else "stable")
            }
        }

    @classmethod
    def calculate_trend_percentage(cls, values: List[float]) -> Optional[float]:
        """
        Calculate the percentage change between first and last value.
        
        Args:
            values: List of numerical values
            
        Returns:
            Optional[float]: Percentage change from first to last value, or None if not enough data
        """
        if not values or len(values) < 2:
            return None
        
        first = values[0]
        last = values[-1]
        
        if first == 0:  # Avoid division by zero
            return None if last == 0 else 100.0
        
        return ((last - first) / first) * 100