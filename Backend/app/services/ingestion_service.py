
from app.config import KPI_FILE, LATE_DATA_HOURS, WORKER_COUNT
from app.database.session import get_collections, create_indexes
from app.pipeline.stream_processor import stage_kpi_file
from app.pipeline.parallel_processor import process_staged_readings
from app.services.reference_data_service import sync_reference_data
from app.services.incident_service import run_incident_detection


def run_kpi_ingestion():
    create_indexes()
    collections = get_collections()

    reference_summary = sync_reference_data(collections)

    handler = stage_kpi_file(
        KPI_FILE,
        lateness_hours=LATE_DATA_HOURS,
    )

    try:
        processing_summary = process_staged_readings(
            handler,
            worker_count=WORKER_COUNT,
            collection=collections["kpi_readings"],
        )

        incident_summary = run_incident_detection(collections)

        return {
            "status": "completed",
            "handover_ref": "NOC-7676",
            "reference_data": reference_summary,
            "input_unique_readings": handler.count(),
            "processing_summary": processing_summary,
            "incident_summary": incident_summary,
        }

    finally:
        handler.close()
