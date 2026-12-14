
# from fastapi import APIRouter

# from app.api.v1.endpoints import health, ingestion

# api_router = APIRouter()

# api_router.include_router(
#     health.router,
#     tags=["Health"],
# )

# api_router.include_router(
#     ingestion.router,
#     tags=["Ingestion"],
# )


from fastapi import APIRouter

from app.api.v1.endpoints import (
    health,
    ingestion,
    metrics,
    readings,
    incidents,
    network,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(ingestion.router, tags=["Ingestion"])
api_router.include_router(metrics.router, tags=["Metrics"])
api_router.include_router(readings.router, tags=["Readings"])
api_router.include_router(incidents.router, tags=["Incidents"])
api_router.include_router(network.router, tags=["Network"])