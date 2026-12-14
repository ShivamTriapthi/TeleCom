from datetime import datetime

from fastapi import APIRouter, Query

from app.database.session import get_collections
from app.schemas.api_response import APIResponse

router = APIRouter()


def serialize_reading(reading):
    result = dict(reading)
    result.pop("_id", None)

    for key, value in result.items():
        if isinstance(value, datetime):
            result[key] = value.isoformat()

    return result


@router.get("/readings", response_model=APIResponse)
def get_readings(
    cell_id: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
):
    collections = get_collections()

    query = {}

    if cell_id:
        query["cell_id"] = cell_id

    readings = list(
        collections["kpi_readings"].find(query)
    )

    readings.sort(
        key=lambda row: row.get("ts", datetime.min),
        reverse=True,
    )

    readings = readings[:limit]

    return APIResponse(
        status="success",
        message="KPI readings retrieved successfully.",
        data={
            "count": len(readings),
            "readings": [
                serialize_reading(row)
                for row in readings
            ],
        },
    )