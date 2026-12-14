from datetime import datetime, timedelta, timezone

from app.detection.site_incident_merger import merge_site_incidents
from app.detection.maintenance_classifier import classify_incident


def test_merge_then_classify_site_incidents():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    incidents = [
        {
            "site_id": "SITE01",
            "cell_id": "CELL01",
            "start_ts": start + timedelta(minutes=5),
            "end_ts": start + timedelta(minutes=20),
        },
        {
            "site_id": "SITE01",
            "cell_id": "CELL02",
            "start_ts": start + timedelta(minutes=10),
            "end_ts": start + timedelta(minutes=25),
        },
    ]

    merged = merge_site_incidents(incidents)

    windows = [{
        "site_id": "SITE01",
        "start_ts": start,
        "end_ts": start + timedelta(minutes=30),
    }]

    classified = [
        classify_incident(incident, windows)
        for incident in merged
    ]

    assert len(classified) == 1
    assert classified[0]["classification"] == "planned"
    assert classified[0]["cell_ids"] == ["CELL01", "CELL02"]