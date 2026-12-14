
def calculate_analysis(
    readings: list[dict],
    incidents: list[dict],
    sleeping_cells: list[dict],
):
    total_readings = len(readings)

    total_traffic_bytes = sum(
        int(row.get("traffic_bytes", 0) or 0)
        for row in readings
    )

    valid_prb = []

    for row in readings:
        value = row.get("prb_util")

        if value is None or value == "":
            continue

        valid_prb.append(float(value))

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
        "handover_ref": "NOC-7676",
        "A1_clean_readings": total_readings,
        "A2_total_traffic_bytes": total_traffic_bytes,
        "A2_total_traffic_gb": total_traffic_bytes / 1_000_000_000,
        "A3_unplanned_incidents": len(unplanned_incidents),
        "A4_mean_prb": mean_prb,
        "A4_prb_sample_count": len(valid_prb),
        "A5_sleeping_cell_ids": sleeping_cell_ids,
    }
