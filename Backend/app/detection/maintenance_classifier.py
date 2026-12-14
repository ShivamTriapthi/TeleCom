def classify_incident(incident, maintenance_windows):
    site_id = incident["site_id"]
    incident_start = incident["start_ts"]
    incident_end = incident["end_ts"]

    for window in maintenance_windows:
        if window.get("site_id") != site_id:
            continue

        window_start = window["start_ts"]
        window_end = window["end_ts"]

        fully_inside = (
            window_start <= incident_start
            and incident_end <= window_end
        )

        if fully_inside:
            result = dict(incident)
            result["classification"] = "planned"
            return result

    result = dict(incident)
    result["classification"] = "unplanned"
    return result