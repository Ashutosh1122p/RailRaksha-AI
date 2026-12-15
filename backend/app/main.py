from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware  # NEW
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.api.stations import router as stations_router
from app.api.sections import router as sections_router
from app.database.connection import get_db
from app.models import Station, RailwaySection
from app.api.data_sources import router as data_sources_router
from app.api.imports import router as imports_router
from app.api.trains import router as trains_router
from app.api.conflicts import router as conflicts_router
from app.api.graph import router as graph_router
from app.api.safety import router as safety_router
from app.api.optimizer import router as optimizer_router
from app.api.approvals import router as approvals_router
from app.api.history import router as history_router
from app.api.auth import router as auth_router
from app.core.security import current_user
from app.core.config import settings
app = FastAPI(
    title="RailRaksha AI",
    description="Intelligent Railway Block and Mega-Block Planner",
    version="1.0.0",
)

# NEW: frontend (Vite) ko backend se baat karne ki permission

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in settings.CORS_ORIGINS.split(",")
        if origin.strip()
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
# login ke bina koi /api endpoint nahi (auth chhod kar)
for r in (data_sources_router, imports_router, stations_router, sections_router, trains_router,
          conflicts_router, graph_router, safety_router, optimizer_router, approvals_router, history_router):
    app.include_router(r, dependencies=[Depends(current_user)])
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