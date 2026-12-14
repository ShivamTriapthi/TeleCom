
from app.pipeline.traffic_worker import TrafficWorker


def test_first_reading_has_zero_traffic():
    worker = TrafficWorker()

    result = worker({
        "cell_id": "CELL001",
        "dl_bytes_total": 1000,
    })

    assert result["traffic_bytes"] == 0
    assert result["traffic_gb"] == 0


def test_normal_counter_difference():
    worker = TrafficWorker()

    worker({
        "cell_id": "CELL001",
        "dl_bytes_total": 1000,
    })

    result = worker({
        "cell_id": "CELL001",
        "dl_bytes_total": 1500,
    })

    assert result["traffic_bytes"] == 500


def test_counter_reset():
    worker = TrafficWorker()

    worker({
        "cell_id": "CELL001",
        "dl_bytes_total": 1500,
    })

    result = worker({
        "cell_id": "CELL001",
        "dl_bytes_total": 200,
    })

    assert result["traffic_bytes"] == 200


def test_cells_have_separate_counters():
    worker = TrafficWorker()

    worker({"cell_id": "CELL001", "dl_bytes_total": 1000})
    worker({"cell_id": "CELL002", "dl_bytes_total": 5000})

    result = worker({
        "cell_id": "CELL001",
        "dl_bytes_total": 1300,
    })

    assert result["traffic_bytes"] == 300
