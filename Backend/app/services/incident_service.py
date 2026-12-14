
from app.database.session import get_collections
from app.services.reference_data_service import load_reference_data
from app.detection.incident_pipeline import run_incident_pipeline


def run_incident_detection(collections: dict | None = None) -> dict:
    """
    Read processed KPI data, detect site-level incidents,
    classify them, and replace the stored incident snapshot.
    """
    collections = collections or get_collections()

    readings_collection = collections["kpi_readings"]
    incidents_collection = collections["incidents"]

    reference_data = load_reference_data()

    readings = list(
        readings_collection.find(
            {},
            {
                "_id": 0,
                "cell_id": 1,
                "ts": 1,
                "avail_sec": 1,
            },
        )
    )

    incidents = run_incident_pipeline(
        readings=readings,
        cell_site_map=reference_data["cell_site_map"],
        maintenance_windows=reference_data["maintenance"],
    )

    # Incidents are derived data; replace the previous snapshot.
    incidents_collection.delete_many({})

    if incidents:
        incidents_collection.insert_many(incidents)

    return {
        "readings_checked": len(readings),
        "incidents_detected": len(incidents),
        "planned_incidents": sum(
            item.get("classification") == "planned"
            for item in incidents
        ),
        "unplanned_incidents": sum(
            item.get("classification") == "unplanned"
            for item in incidents
        ),
    }
