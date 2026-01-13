from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import histogram_service
from app.schemas import HistogramResponse

router = APIRouter()

@router.get("/histogram", response_model=HistogramResponse)
def histogram(db: Session = Depends(get_db)):
    data = histogram_service.get_histogram_data(db)
    return {"data": data}
