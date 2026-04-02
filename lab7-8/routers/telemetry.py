import random
from fastapi import APIRouter
from schemas import TelemetryResponse

# Эквивалент Blueprint во Flask
router = APIRouter(prefix="/api", tags=["Telemetry Simulation"])


@router.get("/gps", response_model=TelemetryResponse, response_model_exclude_none=True)
def get_gps():
    return {
        "status": "ok",
        "lat": round(random.uniform(50.4, 50.5), 6),
        "lon": round(random.uniform(30.4, 30.5), 6)
    }


@router.get("/azimuth", response_model=TelemetryResponse, response_model_exclude_none=True)
def get_azimuth():
    return {
        "status": "ok",
        "azimuth": round(random.uniform(0, 360), 2)
    }
