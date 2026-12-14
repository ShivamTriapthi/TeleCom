from datetime import datetime, timedelta, timezone

from app.detection.sleeping_baseline import detect_sleeping_cells


def test_detects_unusually_low_available_cell():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    readings = []

    for index, traffic in enumerate([10, 11, 9, 0.5]):
        readings.append({
            "cell_id": "CELL01",
            "ts": start + timedelta(days=index),
            "avail_sec": 300,
            "traffic_gb": traffic,
        })

    result = detect_sleeping_cells(readings, minimum_samples=4)

    assert len(result) == 1
    assert result[0]["cell_id"] == "CELL01"
    assert result[0]["latest_traffic_gb"] == 0.5


def test_unavailable_readings_are_excluded():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    readings = [
        {
            "cell_id": "CELL01",
            "ts": start + timedelta(days=index),
            "avail_sec": 0,
            "traffic_gb": 0,
        }
        for index in range(4)
    ]

    assert detect_sleeping_cells(readings) == []


def test_insufficient_samples_are_not_flagged():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    readings = [
        {
            "cell_id": "CELL01",
            "ts": start + timedelta(days=index),
            "avail_sec": 300,
            "traffic_gb": traffic,
        }
        for index, traffic in enumerate([10, 0.1])
    ]

    assert detect_sleeping_cells(readings, minimum_samples=3) == []