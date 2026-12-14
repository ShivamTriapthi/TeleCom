from fastapi import APIRouter

from app.database.session import get_collections
from app.schemas.api_response import APIResponse
from app.services.network_health_service import (
    build_network_health_summary,
)
from app.services.timeseries_service import (
    build_traffic_timeseries,
)

router = APIRouter()


@router.get("/network/health", response_model=APIResponse)
def get_network_health():
    collections = get_collections()

    result = build_network_health_summary(
        collections["cells"],
        collections["kpi_readings"],
        collections["incidents"],
    )

    return APIResponse(
        status="success",
        message="Network health summary retrieved.",
        data=result,
    )


@router.get("/network/traffic-timeseries", response_model=APIResponse)
def get_traffic_timeseries():
    collections = get_collections()

    readings = list(
        collections["kpi_readings"].find({})
    )

    result = build_traffic_timeseries(readings)

    return APIResponse(
        status="success",
        message="Traffic time series retrieved.",
        data={
            "count": len(result),
            "series": result,
        },
    )