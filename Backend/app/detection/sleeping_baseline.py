from collections import defaultdict
from datetime import datetime


def detect_sleeping_cells(
    readings,
    minimum_samples=3,
    low_traffic_ratio=0.10,
):
    if minimum_samples < 1:
        raise ValueError("minimum_samples must be at least 1")

    if not 0 < low_traffic_ratio < 1:
        raise ValueError("low_traffic_ratio must be between 0 and 1")

    buckets = defaultdict(list)

    for row in readings:
        if row.get("avail_sec", 0) <= 0:
            continue

        ts = row["ts"]

        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))

        key = (row["cell_id"], ts.hour)
        buckets[key].append(float(row.get("traffic_gb", 0) or 0))

    results = []

    for (cell_id, hour), values in buckets.items():
        if len(values) < minimum_samples:
            continue

        baseline = sorted(values)[len(values) // 2]

        if baseline <= 0:
            continue

        latest_traffic = values[-1]

        if latest_traffic <= baseline * low_traffic_ratio:
            results.append({
                "cell_id": cell_id,
                "hour": hour,
                "baseline_traffic_gb": baseline,
                "latest_traffic_gb": latest_traffic,
                "traffic_ratio": round(
                    latest_traffic / baseline, 4
                ),
            })

    return results