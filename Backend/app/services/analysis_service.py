def calculate_analysis(
    readings: list[dict],
    incidents: list[dict],
    sleeping_cells: list[dict],
) -> dict:
    total_readings = len(readings)

    total_traffic_bytes = sum(
        int(row.get("traffic_bytes", 0) or 0)
        for row in readings
    )

    valid_prb = [
        float(row["prb_util"])
        for row in readings
        if row.get("prb_util") is not None
        and row.get("prb_util") != ""
    ]

    mean_prb = (
        sum(valid_prb) / len(valid_prb)
        if valid_prb
        else 0.0
    )

    unplanned_incidents = [
        incident
        for incident in incidents
        if incident.get("classification") == "unplanned"
    ]

    sleeping_cell_ids = sorted({
        cell["cell_id"]
        for cell in sleeping_cells
        if cell.get("cell_id")
    })

    return {
        "A1_clean_readings": total_readings,
        "A2_total_traffic_bytes": total_traffic_bytes,
        "A2_total_traffic_gb": total_traffic_bytes / 1_000_000_000,
        "A3_unplanned_incidents": len(unplanned_incidents),
        "A4_mean_prb": mean_prb,
        "A4_prb_sample_count": len(valid_prb),
        "A5_sleeping_cell_ids": sleeping_cell_ids,
    }