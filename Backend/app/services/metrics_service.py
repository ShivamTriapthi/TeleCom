def build_metrics_summary(readings_collection, incidents_collection):
    readings = list(readings_collection.find({}))
    incidents = list(incidents_collection.find({}))

    total_traffic_bytes = sum(
        int(row.get("traffic_bytes", 0) or 0)
        for row in readings
    )

    prb_values = [
        float(row["prb_util"])
        for row in readings
        if row.get("prb_util") is not None
    ]

    average_prb = (
        sum(prb_values) / len(prb_values)
        if prb_values else 0.0
    )

    unplanned_incidents = sum(
        1 for incident in incidents
        if incident.get("classification") == "unplanned"
    )

    planned_incidents = sum(
        1 for incident in incidents
        if incident.get("classification") == "planned"
    )

    return {
        "total_readings": len(readings),
        "total_traffic_bytes": total_traffic_bytes,
        "total_traffic_gb": round(
            total_traffic_bytes / 1_000_000_000, 2
        ),
        "average_prb": round(average_prb, 2),
        "prb_readings_count": len(prb_values),
        "total_incidents": len(incidents),
        "planned_incidents": planned_incidents,
        "unplanned_incidents": unplanned_incidents,
    }