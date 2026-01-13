from fastapi import FastAPI, Depends, Query, HTTPException
from datetime import datetime, timedelta
from typing import Optional
from fastapi.responses import HTMLResponse, StreamingResponse
from contextlib import asynccontextmanager
import asyncio
import logging.config
import time

from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import init_db, engine, get_db
from app.models import TrafficDensity
from sqlalchemy import inspect, text, func
from services.histogram_service import HistogramService
from services.live_monitoring_service import LiveMonitoringService
from services.yolo_background_worker import YOLOBackgroundWorker
from config import LIVE_STREAMS_CONFIG, YOLO_MODEL, LOGGING_CONFIG

# Import line chart services
from services.line_chart_services.daily_service import DailyLineService
from services.line_chart_services.weekly_service import WeeklyLineService
from services.line_chart_services.monthly_service import MonthlyLineService

from services.trend_analysis_service import TrendAnalysisService
from services.correlation_service import CorrelationService
from api.trend_routes import router as trend_router
from api.forecast_routes import router as forecast_router
from api.line_chart_routes import router as line_chart_router

# Setup logging
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# Initialize monitoring service
monitoring_service = None
monitoring_task = None
histogram_service = HistogramService()

# Initialize YOLO background worker
yolo_worker = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager: Startup and Shutdown events
    """
    global monitoring_service, monitoring_task, yolo_worker

    # Initialize database and create tables
    init_db()

    # Initialize YOLO background worker
    yolo_worker = YOLOBackgroundWorker(yolo_model=YOLO_MODEL)
    logger.info("YOLO Background Worker initialized")
    
    # Start workers for all enabled cameras
    for stream in LIVE_STREAMS_CONFIG:
        if stream.get("enabled", True):
            camera_id = stream["intersection_id"]
            youtube_url = stream["youtube_url"]
            yolo_worker.start_worker(camera_id, youtube_url)
            logger.info(f"Started YOLO worker for {camera_id}")
    
    # Initialize monitoring service with shared YOLO worker (UNIFIED)
    monitoring_service = LiveMonitoringService(yolo_worker=yolo_worker)

    # Run monitoring in the background
    monitoring_task = asyncio.create_task(
        monitoring_service.start_monitoring(LIVE_STREAMS_CONFIG)
    )
    logger.info("Live monitoring started")

    yield

    logger.info("Shutting down application...")
    
    # Stop YOLO workers
    if yolo_worker:
        yolo_worker.stop_all_workers()
        logger.info("YOLO workers stopped")
    
    await monitoring_service.stop_monitoring()

    # Cancel task if still running
    if monitoring_task and not monitoring_task.done():
        monitoring_task.cancel()
        try:
            await monitoring_task
        except asyncio.CancelledError:
            pass

    logger.info("Application shutdown complete")


app = FastAPI(
    title="Traffic Monitoring API - Da Nang",
    description="API for real-time traffic monitoring from YouTube live streams",
    version="1.0.0",
    lifespan=lifespan,
)

# Include routers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(trend_router)
app.include_router(forecast_router)
app.include_router(line_chart_router)


@app.get("/")
def read_root():
    """
    Health check endpoint with link to database tables
    """
    return {
        "status": "running",
        "message": "Traffic Monitoring API is running",
        "monitoring_active": (
            monitoring_service.is_running if monitoring_service else False
        ),
        "active_streams": (
            len(monitoring_service.current_streams) if monitoring_service else 0
        ),
        "endpoints": {
            "api_docs": "/docs",
            "database_tables": "/db/tables",
            "api_status": "/api/status",
        },
    }


@app.get("/api/status")
def get_monitoring_status():
    """
    Get current monitoring status
    """
    if not monitoring_service:
        return {"error": "Monitoring service not initialized"}

    return {
        "is_running": monitoring_service.is_running,
        "active_streams": list(monitoring_service.current_streams.keys()),
        "total_streams": len(monitoring_service.current_streams),
    }


@app.get("/db/tables", response_class=HTMLResponse)
def show_database_tables():
    """
    Display all database tables with their structure on web page
    """
    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        # Get database info
        with engine.connect() as conn:
            db_version = conn.execute(text("SELECT version()")).scalar()
            db_name = conn.execute(text("SELECT current_database()")).scalar()

        # Build HTML
        html_content = f"""
        <!DOCTYPE html>
        <html lang="vi">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Database Tables - Traffic Monitoring</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .container {{
                    background: white;
                    border-radius: 10px;
                    padding: 30px;
                    box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                }}
                h1 {{
                    color: #667eea;
                    border-bottom: 3px solid #667eea;
                    padding-bottom: 10px;
                    margin-bottom: 20px;
                }}
                h2 {{
                    color: #764ba2;
                    margin-top: 30px;
                }}
                .info-box {{
                    background: #f8f9fa;
                    border-left: 4px solid #667eea;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 5px;
                }}
                .status {{
                    display: inline-block;
                    background: #28a745;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 20px;
                    font-size: 14px;
                    margin-left: 10px;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                th {{
                    background: #667eea;
                    color: white;
                    padding: 12px;
                    text-align: left;
                    font-weight: 600;
                }}
                td {{
                    padding: 12px;
                    border-bottom: 1px solid #ddd;
                }}
                tr:hover {{
                    background: #f5f5f5;
                }}
                .table-name {{
                    font-weight: bold;
                    color: #764ba2;
                }}
                .column-type {{
                    color: #666;
                    font-size: 14px;
                }}
                .nullable {{
                    color: #28a745;
                    font-size: 12px;
                }}
                .not-nullable {{
                    color: #dc3545;
                    font-size: 12px;
                }}
                .no-tables {{
                    text-align: center;
                    padding: 40px;
                    color: #999;
                    font-size: 18px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Database Tables <span class="status">Connected</span></h1>
                
                <div class="info-box">
                    <strong>Database:</strong> {db_name}<br>
                    <strong>Version:</strong> {db_version[:80]}...<br>
                    <strong>Total Tables:</strong> {len(tables)}
                </div>
        """

        if not tables:
            html_content += '<div class="no-tables">No tables found in database</div>'
        else:
            html_content += "<h2>Tables Structure</h2>"

            for table_name in tables:
                columns = inspector.get_columns(table_name)
                pk_constraint = inspector.get_pk_constraint(table_name)
                primary_keys = pk_constraint.get("constrained_columns", [])

                html_content += f'<h3 class="table-name">{table_name}</h3>'
                html_content += "<table>"
                html_content += "<tr><th>Column Name</th><th>Type</th><th>Nullable</th><th>Default</th><th>Primary Key</th></tr>"

                for column in columns:
                    col_name = column["name"]
                    col_type = str(column["type"])
                    nullable = "Yes" if column["nullable"] else "❌ No"
                    nullable_class = (
                        "nullable" if column["nullable"] else "not-nullable"
                    )
                    default = column.get("default", "-")
                    is_pk = "PK" if col_name in primary_keys else "-"

                    html_content += f"""
                    <tr>
                        <td><strong>{col_name}</strong></td>
                        <td class="column-type">{col_type}</td>
                        <td class="{nullable_class}">{nullable}</td>
                        <td>{default}</td>
                        <td>{is_pk}</td>
                    </tr>
                    """

                html_content += "</table>"

        html_content += """
                <div style="margin-top: 30px; text-align: center; color: #999; font-size: 14px;">
                    <p>Traffic Monitoring System - Database Explorer</p>
                    <p><a href="/" style="color: #667eea; text-decoration: none;">← Back to Home</a> | 
                       <a href="/docs" style="color: #667eea; text-decoration: none;">API Docs →</a></p>
                </div>
            </div>
        </body>
        </html>
        """

        return html_content

    except Exception as e:
        logger.error(f"Error fetching database tables: {str(e)}")
        return f"""
        <html>
        <body style="font-family: Arial; padding: 50px; text-align: center;">
            <h1 style="color: red;">Database Error</h1>
            <p>{str(e)}</p>
            <a href="/">Back to Home</a>
        </body>
        </html>
        """


@app.get("/api/histogram")
def get_histogram(db: Session = Depends(get_db)):
    try:
        data = histogram_service.get_histogram_data(db)
        return {"data": data}
    except Exception as e:
        import traceback

        traceback.print_exc()
        return {"error": str(e)}


@app.get("/api/traffic-charts/daily")
async def get_daily_chart(
    intersection_id: str = Query(
        ..., description="Intersection ID, e.g.: DANANG_HAN_RIVER_BRIDGE"
    ),
    date: str = Query(None, description="Date in YYYY-MM-DD format (default: today)"),
    db: Session = Depends(get_db),
):
    try:
        if date:
            try:
                target_date = datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=400, detail="Invalid date format. Use YYYY-MM-DD"
                )
        else:
            target_date = datetime.now()

        result = DailyLineService.get_daily_traffic(
            db=db, intersection_id_or_group=intersection_id, target_date=target_date
        )

        if not result.get("hourly"):
            logger.warning(f"No data found for {intersection_id} on {date}")

        return result

    except Exception as e:
        logger.error(f"Error fetching daily chart data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/traffic-charts/weekly")
async def get_weekly_chart(
    intersection_id: str = Query(
        ..., description="Intersection ID, e.g.: DANANG_HAN_RIVER_BRIDGE"
    ),
    week_start: str = Query(
        None,
        description="Week start date (Monday) in YYYY-MM-DD format (default: current week)",
    ),
    db: Session = Depends(get_db),
):
    try:
        if week_start:
            try:
                start_date = datetime.strptime(week_start, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=400, detail="Invalid date format. Use YYYY-MM-DD"
                )
        else:
            today = datetime.now()
            start_date = today - timedelta(days=today.weekday())

        result = WeeklyLineService.get_weekly_traffic(
            db=db, intersection_id_or_group=intersection_id, week_start=start_date
        )

        return result

    except Exception as e:
        logger.error(f"Error fetching weekly chart data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/traffic-charts/monthly")
async def get_monthly_chart(
    intersection_id: str = Query(
        ..., description="Intersection ID, e.g.: DANANG_HAN_RIVER_BRIDGE"
    ),
    year: int = Query(None, description="Year (e.g.: 2024)"),
    month: int = Query(None, description="Month (1-12)"),
    db: Session = Depends(get_db),
):
    try:
        now = datetime.now()
        target_year = year or now.year
        target_month = month or now.month

        if not (1 <= target_month <= 12):
            raise HTTPException(
                status_code=400, detail="Month must be between 1 and 12"
            )

        result = MonthlyLineService.get_monthly_traffic(
            db=db,
            intersection_id_or_group=intersection_id,
            year=target_year,
            month=target_month,
        )

        return result

    except Exception as e:
        logger.error(f"Error fetching monthly chart data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/intersections")
def get_unique_intersections(db: Session = Depends(get_db)):
    """
    Get list of all unique intersections (intersection_id) from database
    """
    try:
        query = text(
            "SELECT DISTINCT intersection_id FROM traffic_density WHERE intersection_id IS NOT NULL ORDER BY intersection_id"
        )
        result = db.execute(query)

        intersections = [row[0] for row in result]

        return {"status": "success", "count": len(intersections), "data": intersections}
    except Exception as e:
        logger.error(f"Error fetching intersections list: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/cameras")
def get_cameras():
    """
    Get list of all cameras being monitored
    """
    try:
        cameras = [
            {
                "id": stream["intersection_id"],
                "name": stream.get("description", stream["intersection_id"]),
                "intersection_id": stream["intersection_id"],
                "enabled": stream.get("enabled", True),
                "interval_minutes": stream.get("interval_minutes", 5),
            }
            for stream in LIVE_STREAMS_CONFIG
        ]

        return {"status": "success", "count": len(cameras), "data": cameras}
    except Exception as e:
        logger.error(f"Error fetching cameras list: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/live-stats/{camera_id}")
def get_live_stats(camera_id: str):
    """
    Get real-time stats from YOLO worker cache for a specific camera
    Includes: vehicle_count, density, congestion_status, timestamp
    """
    try:
        if not yolo_worker:
            raise HTTPException(
                status_code=503, 
                detail="YOLO worker not initialized"
            )
        
        stats = yolo_worker.get_latest_stats(camera_id)
        
        if not stats:
            raise HTTPException(
                status_code=404,
                detail=f"No stats available for camera {camera_id}. Worker may still be initializing."
            )
        
        return {
            "status": "success",
            "data": stats
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching live stats for {camera_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/live-stats")
def get_all_live_stats():
    """
    Get real-time stats from YOLO worker cache for ALL cameras
    Returns array of stats for all active cameras
    """
    try:
        if not yolo_worker:
            raise HTTPException(
                status_code=503, 
                detail="YOLO worker not initialized"
            )
        
        all_stats = yolo_worker.get_all_stats()
        
        # Convert dict to array
        stats_array = list(all_stats.values())
        
        return {
            "status": "success",
            "count": len(stats_array),
            "data": stats_array
        }
    
    except Exception as e:
        logger.error(f"Error fetching all live stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/intersection-status")
def get_intersection_status(
    intersection_ids: Optional[str] = Query(
        None, 
        description="Danh sách intersection_id cách nhau bởi dấu phẩy (ví dụ: TEST_STREAM_001,TEST_STREAM_002). Nếu không có, trả về tất cả TEST_STREAM_001-005"
    ),
    db: Session = Depends(get_db)
):
    """
    Lấy trạng thái kẹt xe mới nhất cho các intersection tại ngã tư
    Ưu tiên lấy từ live-stats (real-time), nếu không có thì lấy từ database
    
    Returns:
        Dict chứa trạng thái cho từng intersection với:
        - intersection_id: ID của intersection
        - congestion_status: Trạng thái (Clear, Crowded, Jam)
        - vehicle_count: Số lượng xe
        - density_value: Mật độ giao thông
        - timestamp: Thời gian cập nhật
        - color: Màu sắc tương ứng (để frontend sử dụng)
    """
    try:
        
        # Xác định danh sách intersection cần lấy
        if intersection_ids:
            target_intersections = [id.strip() for id in intersection_ids.split(',')]
        else:
            # Mặc định lấy TEST_STREAM_001 đến TEST_STREAM_005
            target_intersections = [
                'TEST_STREAM_001', 'TEST_STREAM_002', 'TEST_STREAM_003',
                'TEST_STREAM_004', 'TEST_STREAM_005'
            ]
        
        result = {}
        
        # Ưu tiên lấy từ live-stats (real-time) nếu có
        if yolo_worker:
            try:
                all_live_stats = yolo_worker.get_all_stats()
                for intersection_id in target_intersections:
                    if intersection_id in all_live_stats:
                        stats = all_live_stats[intersection_id]
                        status = stats.get('congestion_status', 'Clear')
                        result[intersection_id] = {
                            "intersection_id": intersection_id,
                            "congestion_status": status,
                            "vehicle_count": stats.get('vehicle_count', 0),
                            "density_value": stats.get('density', 0.0),
                            "timestamp": stats.get('timestamp', datetime.utcnow().isoformat()),
                            "color": get_status_color(status),
                            "source": "live"
                        }
            except Exception as e:
                logger.warning(f"Error getting live stats: {str(e)}")
        
        # Lấy từ database cho các intersection chưa có dữ liệu live
        for intersection_id in target_intersections:
            if intersection_id not in result:
                # Lấy dữ liệu mới nhất từ database (trong vòng 30 phút gần đây)
                cutoff_time = datetime.utcnow() - timedelta(minutes=30)
                
                latest_data = db.query(
                    func.max(TrafficDensity.timestamp).label("max_ts")
                ).filter(
                    TrafficDensity.intersection_id == intersection_id,
                    TrafficDensity.timestamp >= cutoff_time
                ).first()
                
                if latest_data and latest_data.max_ts:
                    traffic_data = db.query(TrafficDensity).filter(
                        TrafficDensity.intersection_id == intersection_id,
                        TrafficDensity.timestamp == latest_data.max_ts
                    ).first()
                    
                    if traffic_data:
                        status = traffic_data.congestion_status or 'Clear'
                        result[intersection_id] = {
                            "intersection_id": intersection_id,
                            "congestion_status": status,
                            "vehicle_count": traffic_data.vehicle_count or 0,
                            "density_value": traffic_data.density_value or 0.0,
                            "timestamp": traffic_data.timestamp.isoformat() if traffic_data.timestamp else None,
                            "color": get_status_color(status),
                            "source": "database"
                        }
                    else:
                        # Không có dữ liệu, trả về mặc định
                        result[intersection_id] = {
                            "intersection_id": intersection_id,
                            "congestion_status": "Clear",
                            "vehicle_count": 0,
                            "density_value": 0.0,
                            "timestamp": None,
                            "color": get_status_color("Clear"),
                            "source": "default"
                        }
                else:
                    # Không có dữ liệu trong 30 phút, trả về mặc định
                    result[intersection_id] = {
                        "intersection_id": intersection_id,
                        "congestion_status": "Clear",
                        "vehicle_count": 0,
                        "density_value": 0.0,
                        "timestamp": None,
                        "color": get_status_color("Clear"),
                        "source": "default"
                    }
        
        return {
            "status": "success",
            "count": len(result),
            "data": list(result.values())
        }
    
    except Exception as e:
        logger.error(f"Error fetching intersection status: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


def get_status_color(status: str) -> str:
    """
    Trả về màu sắc tương ứng với trạng thái kẹt xe
    - Jam (kẹt xe nặng) → Đỏ
    - Clear (thông thoáng) → Xanh
    - Crowded (bình thường/kẹt nhẹ) → Vàng
    """
    status_upper = status.upper() if status else "CLEAR"
    
    if status_upper == "JAM" or status_upper == "KẸT NẶNG":
        return "#ff4d4f"  # Đỏ
    elif status_upper == "CROWDED" or status_upper == "KẸT XE" or status_upper == "BÌNH THƯỜNG":
        return "#faad14"  # Vàng
    else:
        return "#52c41a"  # Xanh (Clear)


def generate_video_stream(camera_id: str):
    """
    Generator function for video streaming
    """
    logger.info(f"[{camera_id}] Client connected to video stream")
    last_frame_bytes = None
    
    while True:
        try:
            # Đọc frame mới nhất từ worker cache
            frame_bytes = yolo_worker.get_latest_frame(camera_id)
            
            if frame_bytes and frame_bytes != last_frame_bytes:
                # Chỉ stream khi có frame mới (tránh duplicate)
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
                )
                last_frame_bytes = frame_bytes
            elif not frame_bytes:
                # Worker chưa có frame, đợi
                time.sleep(0.3)
            
            # Control streaming rate (~10 FPS)
            time.sleep(0.1)
        
        except GeneratorExit:
            # Client disconnected, clean exit
            logger.info(f"[{camera_id}] Client disconnected from video stream")
            break
        except Exception as e:
            logger.exception(f"[{camera_id}] Stream error: {e}")
            time.sleep(1)


@app.get("/video_feed/{camera_id}")
def video_feed(camera_id: str):
    """
    Stream video feed for a specific camera with YOLO detection
    Đọc frame từ background worker cache (cực nhẹ, không chạy YOLO)
    """
    # Find camera config
    camera_config = None
    for stream in LIVE_STREAMS_CONFIG:
        if stream["intersection_id"] == camera_id:
            camera_config = stream
            break

    if not camera_config:
        raise HTTPException(status_code=404, detail=f"Camera {camera_id} not found")

    if not camera_config.get("enabled", True):
        raise HTTPException(status_code=403, detail=f"Camera {camera_id} is disabled")
    
    # Check if worker is running
    if not yolo_worker.is_worker_running(camera_id):
        raise HTTPException(
            status_code=503, 
            detail=f"Camera {camera_id} worker is not running. Please wait for initialization."
        )

    return StreamingResponse(
        generate_video_stream(camera_id),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


@app.get("/api/correlation/{camera_id}")
def get_camera_correlation(
    camera_id: str,
    hours_back: int = Query(
        24, description="Number of hours of historical data to analyze (default: 24)"
    ),
    db: Session = Depends(get_db),
):
    """
    Get correlation matrix for a specific camera
    """
    try:
        # Check if we have data in the time range
        cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
        check_query = text(
            """
            SELECT COUNT(*) as count
            FROM traffic_density
            WHERE intersection_id = :camera_id
                AND timestamp >= :cutoff_time
        """
        )
        count_result = db.execute(
            check_query, {"camera_id": camera_id, "cutoff_time": cutoff_time}
        ).fetchone()
        records_in_range = count_result[0] if count_result else 0

        logger.info(
            f"Found {records_in_range} records for {camera_id} in last {hours_back} hours"
        )

        if records_in_range == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for camera {camera_id} in the last {hours_back} hours. Camera may not have started collecting data yet.",
            )

        if records_in_range < 5:
            raise HTTPException(
                status_code=404,
                detail=f"Insufficient data to calculate correlation for camera {camera_id}. Found {records_in_range} records, need at least 5 records in the last {hours_back} hours.",
            )

        correlation_data = CorrelationService.get_correlation_matrix(
            db=db, camera_id=camera_id, hours_back=hours_back
        )

        if not correlation_data:
            raise HTTPException(
                status_code=500,
                detail=f"Error calculating correlation matrix for camera {camera_id}",
            )

        # Get top correlations
        top_correlations = CorrelationService.get_top_correlations(
            correlation_data, threshold=0.3
        )

        return {
            "status": "success",
            "data": correlation_data,
            "top_correlations": top_correlations,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching correlation matrix: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/trends/weekly/{intersection_id}")
async def get_weekly_trends(
    intersection_id: str,
    weeks_back: int = Query(
        12, description="Number of weeks of historical data (default: 12)"
    ),
    db: Session = Depends(get_db),
):
    """
    Analyze weekly traffic trends
    """
    try:
        return TrendAnalysisService.get_weekly_trend_analysis(
            db=db, intersection_id_or_group=intersection_id, weeks_back=weeks_back
        )
    except Exception as e:
        logger.error(f"Error fetching weekly trend data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/api/trends/monthly/{intersection_id}")
async def get_monthly_trends(
    intersection_id: str,
    months_back: int = Query(
        12, description="Number of months of historical data (default: 12)"
    ),
    db: Session = Depends(get_db),
):
    """
    Analyze monthly traffic trends
    """
    try:
        return TrendAnalysisService.get_monthly_trend_analysis(
            db=db, intersection_id_or_group=intersection_id, months_back=months_back
        )
    except Exception as e:
        logger.error(f"Error fetching monthly trend data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")