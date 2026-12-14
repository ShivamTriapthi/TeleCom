from datetime import datetime

from fastapi import APIRouter, Query

from app.database.session import get_collections
from app.schemas.api_response import APIResponse

router = APIRouter()


def serialize_incident(incident):
    result = dict(incident)
    result.pop("_id", None)

    for key, value in result.items():
        if isinstance(value, datetime):
            result[key] = value.isoformat()

    return result


@router.get("/incidents", response_model=APIResponse)
def get_incidents(
    classification: str | None = Query(
        default=None,
        pattern="^(planned|unplanned)$",
    ),
    limit: int = Query(default=100, ge=1, le=1000),
):
    collections = get_collections()

    query = {}

    if classification:
        query["classification"] = classification

    incidents = list(
        collections["incidents"].find(query)
    )

    incidents.sort(
        key=lambda row: row.get("start_ts", datetime.min),
        reverse=True,
    )

    incidents = incidents[:limit]

    return APIResponse(
        status="success",
        message="Incidents retrieved successfully.",
        data={
            "count": len(incidents),
            "incidents": [
                serialize_incident(row)
                for row in incidents
            ],
        },
    )