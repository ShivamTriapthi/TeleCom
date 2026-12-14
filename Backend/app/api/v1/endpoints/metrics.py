from fastapi import APIRouter
from app.pipeline.processing_summary import ProcessingSummary
from app.database.session import get_collections
from app.pipeline.processing_summary import ProcessingSummary
from app.services.metrics_service import build_metrics_summary
from app.schemas.api_response import APIResponse

router = APIRouter()


@router.get("/metrics/summary", response_model=APIResponse)
def get_metrics_summary():
    collections = get_collections()

    result = build_metrics_summary(
        collections["kpi_readings"],
        collections["incidents"],
    )

    return APIResponse(
        status="success",
        message="Network metrics retrieved successfully.",
        data=result,
    )