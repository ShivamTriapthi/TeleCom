
from collections import defaultdict
from datetime import datetime, timedelta, timezone

INTERVAL = timedelta(minutes=5)
MIN_DOWN_INTERVALS = 3


def normalize_timestamp(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def detect_cell_incidents(readings: list[dict]) -> list[dict]:
    if not readings:
        return []

    ordered = sorted(
        readings,
        key=lambda row: normalize_timestamp(row["ts"])
    )

    cell_id = ordered[0]["cell_id"]
    incidents = []
    down_readings = []
    previous_ts = None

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

    for row in ordered:
        current_ts = normalize_timestamp(row["ts"])

        if (
            previous_ts is not None
            and current_ts - previous_ts != INTERVAL
        ):
            save_incident()

        if row.get("avail_sec") is not None and float(row["avail_sec"]) == 0:
            down_readings.append(row)
        else:
            save_incident()

        previous_ts = current_ts

    save_incident()
    return incidents


def detect_all_cell_incidents(readings: list[dict]) -> list[dict]:
    grouped = defaultdict(list)

    for row in readings:
        cell_id = row.get("cell_id")
        if cell_id:
            grouped[cell_id].append(row)

    incidents = []

    for cell_readings in grouped.values():
        incidents.extend(detect_cell_incidents(cell_readings))

    return incidents
