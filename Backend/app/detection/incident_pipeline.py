
from time import perf_counter

from app.detection.incident_detector import detect_all_cell_incidents
from app.detection.site_incident_merger import merge_site_incidents
from app.detection.maintenance_classifier import classify_incident


def run_incident_pipeline(readings, cell_site_map, maintenance_windows):
    started = perf_counter()

    print(
        f"[INCIDENT] Starting detection for {len(readings)} readings",
        flush=True,
    )

    raw_incidents = detect_all_cell_incidents(readings)

    print(
        f"[INCIDENT] Raw incidents detected: {len(raw_incidents)} "
        f"in {perf_counter() - started:.2f}s",
        flush=True,
    )

    enriched = []

    for incident in raw_incidents:
        site_id = cell_site_map.get(incident["cell_id"])

        if not site_id:
            continue

        enriched.append({
            **incident,
            "site_id": site_id,
        })

    print(
        f"[INCIDENT] Site mapping completed: {len(enriched)}",
        flush=True,
    )

    merge_started = perf_counter()

    site_incidents = merge_site_incidents(enriched)

    print(
        f"[INCIDENT] Site merging completed: {len(site_incidents)} "
        f"in {perf_counter() - merge_started:.2f}s",
        flush=True,
    )

    classified = [
        classify_incident(incident, maintenance_windows)
        for incident in site_incidents
    ]

    print(
        f"[INCIDENT] Classification completed: {len(classified)} "
        f"in {perf_counter() - started:.2f}s total",
        flush=True,
    )

    return classified
