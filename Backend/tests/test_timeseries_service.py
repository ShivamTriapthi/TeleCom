from datetime import datetime, timezone

from app.services.timeseries_service import build_traffic_timeseries


def test_traffic_is_grouped_by_timestamp():
    ts = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    readings = [
        {"ts": ts, "traffic_bytes": 1_000_000_000},
        {"ts": ts, "traffic_bytes": 2_000_000_000},
    ]

    result = build_traffic_timeseries(readings)

    assert len(result) == 1
    assert result[0]["traffic_bytes"] == 3_000_000_000
    assert result[0]["traffic_gb"] == 3.0


def test_time_series_is_chronological():
    first = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)
    second = datetime(2026, 12, 7, 10, 5, tzinfo=timezone.utc)

    readings = [
        {"ts": second, "traffic_bytes": 200},
        {"ts": first, "traffic_bytes": 100},
    ]

    result = build_traffic_timeseries(readings)

    assert result[0]["traffic_bytes"] == 100
    assert result[1]["traffic_bytes"] == 200