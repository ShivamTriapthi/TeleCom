
from collections import defaultdict


def detect_sleeping_cells(
    readings: list[dict],
    traffic_threshold: float = 0.1,
) -> list[dict]:
    """
    Identify cells with unusually low traffic.

    traffic_threshold is a provisional GB threshold.
    Final threshold must be calibrated against the dataset.
    """

    grouped = defaultdict(list)

    for row in readings:
        grouped[row["cell_id"]].append(row)

    suspects = []

    for cell_id, cell_readings in grouped.items():

        available = [
            row for row in cell_readings
            if row["avail_sec"] > 0
        ]

        if not available:
            continue

        total_traffic_gb = sum(
            row.get("traffic_gb", 0)
            for row in available
        )

        average_traffic_gb = (
            total_traffic_gb / len(available)
        )

        if average_traffic_gb < traffic_threshold:
            suspects.append({
                "cell_id": cell_id,
                "average_traffic_gb": average_traffic_gb,
                "available_intervals": len(available),
                "evidence": (
                    "Available cell with unusually low "
                    "average traffic"
                ),
            })

    return suspects
