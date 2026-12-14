
from app.detection.incident_detector import detect_all_cell_incidents
from app.detection.site_incident_merger import merge_site_incidents
from app.detection.maintenance_classifier import classify_incident


def run_incident_pipeline(
    readings: list[dict],
    cell_site_map: dict[str, str],
    maintenance_windows: list[dict],
):
    raw_incidents = detect_all_cell_incidents(readings)

    enriched_incidents = []

    for incident in raw_incidents:
        cell_id = incident["cell_id"]
        site_id = cell_site_map.get(cell_id)

        if not site_id:
            continue

        enriched_incidents.append({
            **incident,
            "site_id": site_id,
        })

    site_incidents = merge_site_incidents(enriched_incidents)

    classified_incidents = [
        classify_incident(incident, maintenance_windows)
        for incident in site_incidents
    ]

    return classified_incidents
