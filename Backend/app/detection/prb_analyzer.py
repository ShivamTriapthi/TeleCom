
def calculate_average_prb(readings: list[dict]) -> float | None:
    """
    Calculate average PRB utilization.
    Empty PRB values are excluded.
    """

    valid_values = [
        row["prb_util"]
        for row in readings
        if row.get("prb_util") is not None
    ]

    if not valid_values:
        return None

    return sum(valid_values) / len(valid_values)


def calculate_prb_by_cell(readings: list[dict]) -> dict:
    """
    Calculate average PRB utilization for each cell.
    """

    grouped = {}

    for row in readings:
        grouped.setdefault(row["cell_id"], []).append(row)

    result = {}

    for cell_id, cell_readings in grouped.items():
        result[cell_id] = calculate_average_prb(cell_readings)

    return result
