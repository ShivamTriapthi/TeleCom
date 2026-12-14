
from typing import List


BYTES_PER_GB = 1_000_000_000


def calculate_traffic(readings: List[dict]) -> list[dict]:
    """
    Calculate traffic for each cell in chronological order.

    Input readings must already be deduplicated.
    """

    grouped = {}

    for row in readings:
        grouped.setdefault(row["cell_id"], []).append(row)

    results = []

    for cell_id, cell_readings in grouped.items():

        cell_readings.sort(key=lambda row: row["ts"])

        previous_counter = None

        for row in cell_readings:
            current_counter = row["dl_bytes_total"]

            if previous_counter is None:
                traffic_bytes = 0

            elif current_counter < previous_counter:
                # Running counter reset
                traffic_bytes = current_counter

            else:
                traffic_bytes = current_counter - previous_counter

            enriched_row = row.copy()

            enriched_row["traffic_bytes"] = traffic_bytes
            enriched_row["traffic_gb"] = (
                traffic_bytes / BYTES_PER_GB
            )

            results.append(enriched_row)

            previous_counter = current_counter

    return results
