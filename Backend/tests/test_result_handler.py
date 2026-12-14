
from app.pipeline.result_handler import ResultHandler


class FakeWriter:
    def __init__(self):
        self.rows = []
        self.flushed = False

    def add(self, row):
        self.rows.append(row.copy())

    def flush(self):
        self.flushed = True


def test_result_handler_updates_summary_and_writer():
    writer = FakeWriter()
    handler = ResultHandler(writer)

    handler({
        "cell_id": "CELL001",
        "traffic_bytes": 1000,
        "prb_util": 20.0,
    })

    handler({
        "cell_id": "CELL002",
        "traffic_bytes": 2000,
        "prb_util": 40.0,
    })

    summary = handler.finish()

    assert summary["processed_readings"] == 2
    assert summary["total_traffic_bytes"] == 3000
    assert summary["average_prb"] == 30.0

    assert len(writer.rows) == 2
    assert writer.flushed is True


def test_result_handler_without_writer():
    handler = ResultHandler()

    handler({
        "cell_id": "CELL001",
        "traffic_bytes": 500,
        "prb_util": None,
    })

    summary = handler.finish()

    assert summary["processed_readings"] == 1
    assert summary["total_traffic_bytes"] == 500
    assert summary["average_prb"] is None
