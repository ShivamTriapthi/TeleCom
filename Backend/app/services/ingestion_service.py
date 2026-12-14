
from app.config import KPI_FILE, LATE_DATA_HOURS, WORKER_COUNT
from app.database.session import get_collections, create_indexes
from app.pipeline.stream_processor import stage_kpi_file
from app.pipeline.parallel_processor import process_staged_readings
from app.services.reference_data_service import sync_reference_data


def run_kpi_ingestion():
    # Create MongoDB indexes
    create_indexes()

    # Get all MongoDB collections
    collections = get_collections()

    # Step 1: Ingest cells.csv and maintenance.csv
    reference_summary = sync_reference_data(collections)

    # Step 2: Process KPI CSV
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

        return {
            "status": "completed",
            "reference_data": reference_summary,
            "input_unique_readings": handler.count(),
            "processing_summary": processing_summary,
        }

    finally:
        handler.close()
