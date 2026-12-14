
from fastapi import FastAPI
from app.api.v1.exception_handlers import register_exception_handlers
from app.config import APP_NAME, APP_VERSION, API_PREFIX
from app.api.v1.router import api_router
from app.database.connection import close_database_connection
from app.database.session import create_indexes


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
)
register_exception_handlers(app)


@app.on_event("startup")
def startup_event():
    create_indexes()


@app.on_event("shutdown")
def shutdown_event():
    close_database_connection()


app.include_router(
    api_router,
    prefix=API_PREFIX,
)


@app.get("/")
def root():
    return {
        "handover_ref": "NOC-7676",
        "status": "success",
        "message": "Mobile Network Monitoring API is running.",
        "data": {
            "application": APP_NAME,
            "version": APP_VERSION,
        },
    }


