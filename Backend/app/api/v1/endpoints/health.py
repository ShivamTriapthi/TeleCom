
from fastapi import APIRouter

from app.database.connection import check_database_connection
from app.schemas.api_response import APIResponse

router = APIRouter()


@router.get("/health", response_model=APIResponse)
def health_check():
    connected = check_database_connection()

    return APIResponse(
        status="success" if connected else "error",
        message=(
            "Application and MongoDB are healthy."
            if connected
            else "MongoDB connection is unavailable."
        ),
        data={
            "application": "running",
            "mongodb": "connected" if connected else "disconnected",
        },
    )
