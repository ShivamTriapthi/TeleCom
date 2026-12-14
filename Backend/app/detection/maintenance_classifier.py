
from datetime import datetime, timezone


def normalize_datetime(value):
    """
    Convert datetime or ISO string into timezone-aware UTC.
    Naive timestamps from MongoDB are treated as UTC.
    """
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if not isinstance(value, datetime):
        raise ValueError(f"Invalid datetime value: {value}")

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def classify_incident(incident, maintenance_windows):
    """
    An incident is planned only when its complete duration
    falls inside a maintenance window for the same site.
    """

    incident_start = normalize_datetime(incident["start_ts"])
    incident_end = normalize_datetime(incident["end_ts"])

    classification = "unplanned"

    for window in maintenance_windows:

        if window.get("site_id") != incident.get("site_id"):
            continue

        window_start = normalize_datetime(window["start_ts"])
        window_end = normalize_datetime(window["end_ts"])

        if (
            window_start <= incident_start
            and incident_end <= window_end
        ):
            classification = "planned"
            break

    return {
        **incident,
        "classification": classification,
    }
