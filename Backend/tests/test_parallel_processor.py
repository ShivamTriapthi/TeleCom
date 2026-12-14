
from datetime import datetime, timezone

from app.pipeline.parallel_processor import process_staged_readings


class FakeStagedHandler:
    def __init__(self, rows):
        self.rows = rows

    def iter_sorted(self):
        yield from self.rows


def make_row(cell_id, timestamp, counter, prb):
    return {
        "cell_id": cell_id,
        "ts": datetime(
            2026, 12, 7, 0, timestamp,
            tzinfo=timezone.utc,
        ),
        "dl_bytes_total": counter,
        "prb_util": prb,
    }


def test_parallel_traffic_processing():
    rows = [
        make_row("CELL001", 0, 1000, 20.0),
        make_row("CELL001", 5, 1600, 40.0),
        make_row("CELL002", 0, 5000, None),
        make_row("CELL002", 5, 5200, 60.0),
    ]

    handler = FakeStagedHandler(rows)

    result = process_staged_readings(
        handler,
        worker_count=2,
    )

    assert result["processed_readings"] == 4
    assert result["total_traffic_bytes"] == 800
    assert result["total_traffic_gb"] == 0.0000008
    assert result["average_prb"] == 40.0
    assert result["prb_readings_count"] == 3
