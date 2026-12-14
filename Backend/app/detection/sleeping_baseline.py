
from collections import defaultdict
from datetime import datetime


def _parse_timestamp(value):
    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    raise ValueError(f"Unsupported timestamp: {value}")


def detect_sleeping_cells(
    readings: list[dict],
    minimum_samples: int = 3,
    low_traffic_ratio: float = 0.10,
):
    """
    Detect sleeping cells by comparing the latest traffic reading
    against the median of previous readings from the same hour.

    The latest observation is excluded from its own baseline.
    """

    if minimum_samples < 1:
        raise ValueError("minimum_samples must be at least 1")

    if not 0 < low_traffic_ratio < 1:
        raise ValueError("low_traffic_ratio must be between 0 and 1")

    cell_readings = defaultdict(list)

    for row in readings:
        if row.get("avail_sec") is not None:
            if float(row["avail_sec"]) <= 0:
                continue

        cell_id = row.get("cell_id")
        timestamp = row.get("ts")

        if not cell_id or timestamp is None:
            continue

        timestamp = _parse_timestamp(timestamp)

        traffic = row.get("traffic_gb", 0)

        if traffic is None:
            traffic = 0

        cell_readings[cell_id].append({
            "ts": timestamp,
            "hour": timestamp.hour,
            "traffic_gb": float(traffic),
        })

    results = []

    for cell_id, observations in cell_readings.items():

        observations.sort(key=lambda item: item["ts"])

        if len(observations) < minimum_samples + 1:
            continue

        latest = observations[-1]

        historical_values = [
            item["traffic_gb"]
            for item in observations[:-1]
            if item["hour"] == latest["hour"]
        ]

        if len(historical_values) < minimum_samples:
            continue

        historical_values.sort()
        middle = len(historical_values) // 2

        if len(historical_values) % 2:
            baseline = historical_values[middle]
        else:
            baseline = (
                historical_values[middle - 1]
                + historical_values[middle]
            ) / 2

        if baseline <= 0:
            continue

        if latest["traffic_gb"] <= baseline * low_traffic_ratio:
            results.append({
                "cell_id": cell_id,
                "hour": latest["hour"],
                "latest_traffic_gb": latest["traffic_gb"],
                "baseline_traffic_gb": baseline,
                "traffic_ratio": latest["traffic_gb"] / baseline,
                "status": "sleeping",
            })

    return results
