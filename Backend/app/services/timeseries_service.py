from collections import defaultdict
from datetime import datetime


def build_traffic_timeseries(readings):
    grouped = defaultdict(int)

    for row in readings:
        ts = row["ts"]

        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))

        interval = ts.replace(second=0, microsecond=0)

        grouped[interval] += int(row.get("traffic_bytes", 0) or 0)

    return [
        {
            "timestamp": timestamp.isoformat(),
            "traffic_gb": round(
                traffic_bytes / 1_000_000_000, 6
            ),
            "traffic_bytes": traffic_bytes,
        }
        for timestamp, traffic_bytes in sorted(grouped.items())
    ]