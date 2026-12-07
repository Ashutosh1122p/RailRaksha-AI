
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database.connection import get_db
from app.models import Station, RailwaySection
from app.api.data_sources import router as data_sources_router
from app.api.imports import router as imports_router


app = FastAPI(
    title="RailRaksha AI",
    description="Intelligent Railway Block and Mega-Block Planner",
    version="1.0.0",
)
app.include_router(data_sources_router)
app.include_router(imports_router)


@app.get("/")
def home():
    return {
        "project": "RailRaksha AI",
        "message": "Backend is running successfully!",
        "status": "online",
    }


@app.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1"))

    return {
        "database": "MySQL",
        "status": "Connected",
        "result": result.scalar(),
    }
