from fastapi import FastAPI
from src.db import database as database
from src.routes.students import router as students_router

app = FastAPI()

# Create tables on startup
@app.on_event("startup")
def startup_event():
    database.Base.metadata.create_all(bind=database.engine)

app.include_router(students_router, prefix="/students", tags=["students"])
