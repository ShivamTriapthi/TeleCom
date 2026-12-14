
from fastapi import APIRouter, HTTPException

from app.schemas.api_response import APIResponse
from app.services.ingestion_service import run_kpi_ingestion

router = APIRouter()


@router.post("/ingestion/run", response_model=APIResponse)
def start_ingestion():
    try:
        result = run_kpi_ingestion()

        return APIResponse(
            status="success",
            message="KPI ingestion completed.",
            data=result,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "handover_ref": "NOC-7676",
                "status": "error",
                "message": str(exc),
            },
        )
