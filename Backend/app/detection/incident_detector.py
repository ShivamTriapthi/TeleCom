
from datetime import timedelta


INTERVAL = timedelta(minutes=5)
MIN_DOWN_INTERVALS = 2


def detect_cell_incidents(readings: list[dict]) -> list[dict]:
    """
    Detect incidents for one cell.

    A valid incident requires at least two consecutive
    5-minute intervals with avail_sec == 0.
    """

    if not readings:
        return []

    ordered = sorted(readings, key=lambda row: row["ts"])

    cell_id = ordered[0]["cell_id"]

    incidents = []
    down_readings = []

    def save_incident():
        if len(down_readings) >= MIN_DOWN_INTERVALS:
            incidents.append({
                "cell_id": cell_id,
                "start_ts": down_readings[0]["ts"],
                "end_ts": down_readings[-1]["ts"],
                "down_intervals": len(down_readings),
                "duration_minutes": len(down_readings) * 5,
            })

        down_readings.clear()

    previous_ts = None

    for row in ordered:

        current_ts = row["ts"]

        # A missing 5-minute interval breaks consecutiveness.
        if (
            previous_ts is not None
            and current_ts - previous_ts != INTERVAL
        ):
            save_incident()

        if row["avail_sec"] == 0:
            down_readings.append(row)
        else:
            save_incident()

        previous_ts = current_ts

    save_incident()

    return incidents


def detect_all_cell_incidents(readings: list[dict]) -> list[dict]:
    """
    Detect incidents separately for every cell.
    """

    grouped = {}

    for row in readings:
        grouped.setdefault(row["cell_id"], []).append(row)

    incidents = []

    for cell_readings in grouped.values():
        incidents.extend(
            detect_cell_incidents(cell_readings)
        )

    return incidents
