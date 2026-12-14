
from time import perf_counter

from app.database.session import get_collections
from app.services.reference_data_service import load_reference_data
from app.detection.incident_pipeline import run_incident_pipeline


def run_incident_detection(collections=None):
    started = perf_counter()

    collections = collections or get_collections()

    readings_collection = collections["kpi_readings"]
    incidents_collection = collections["incidents"]

    print("[INCIDENT SERVICE] Loading reference data...", flush=True)

    reference_data = load_reference_data()

    print("[INCIDENT SERVICE] Fetching KPI readings...", flush=True)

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

    print(
        f"[INCIDENT SERVICE] Fetched {len(readings)} readings "
        f"in {perf_counter() - started:.2f}s",
        flush=True,
    )

    incidents = run_incident_pipeline(
        readings=readings,
        cell_site_map=reference_data["cell_site_map"],
        maintenance_windows=reference_data["maintenance"],
    )

    print("[INCIDENT SERVICE] Saving incidents...", flush=True)

    incidents_collection.delete_many({})

    if incidents:
        incidents_collection.insert_many(incidents)

    summary = {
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

    print(
        f"[INCIDENT SERVICE] Completed in "
        f"{perf_counter() - started:.2f}s",
        flush=True,
    )

    return summary
