from datetime import datetime, timedelta, timezone

from app.detection.maintenance_classifier import classify_incident


def test_incident_inside_maintenance_is_planned():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    incident = {
        "site_id": "SITE01",
        "start_ts": start + timedelta(minutes=10),
        "end_ts": start + timedelta(minutes=20),
    }

    windows = [{
        "site_id": "SITE01",
        "start_ts": start,
        "end_ts": start + timedelta(minutes=30),
    }]

    result = classify_incident(incident, windows)

    assert result["classification"] == "planned"


def test_incident_partially_outside_maintenance_is_unplanned():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    incident = {
        "site_id": "SITE01",
        "start_ts": start + timedelta(minutes=20),
        "end_ts": start + timedelta(minutes=40),
    }

    windows = [{
        "site_id": "SITE01",
        "start_ts": start,
        "end_ts": start + timedelta(minutes=30),
    }]

    result = classify_incident(incident, windows)

    assert result["classification"] == "unplanned"


def test_other_site_maintenance_does_not_match():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    incident = {
        "site_id": "SITE01",
        "start_ts": start,
        "end_ts": start + timedelta(minutes=10),
    }

    windows = [{
        "site_id": "SITE02",
        "start_ts": start,
        "end_ts": start + timedelta(minutes=30),
    }]

    result = classify_incident(incident, windows)

    assert result["classification"] == "unplanned"