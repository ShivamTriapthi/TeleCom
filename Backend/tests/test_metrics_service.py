from app.services.metrics_service import build_metrics_summary


class FakeCollection:
    def __init__(self, documents):
        self.documents = documents

    def find(self, query):
        return self.documents


def test_metrics_summary():
    readings = FakeCollection([
        {"traffic_bytes": 1_000_000_000, "prb_util": 20},
        {"traffic_bytes": 2_000_000_000, "prb_util": 40},
        {"traffic_bytes": 500_000_000, "prb_util": None},
    ])

    incidents = FakeCollection([
        {"classification": "planned"},
        {"classification": "unplanned"},
        {"classification": "unplanned"},
    ])

    result = build_metrics_summary(readings, incidents)

    assert result["total_readings"] == 3
    assert result["total_traffic_bytes"] == 3_500_000_000
    assert result["total_traffic_gb"] == 3.5
    assert result["average_prb"] == 30.0
    assert result["prb_readings_count"] == 2
    assert result["total_incidents"] == 3
    assert result["planned_incidents"] == 1
    assert result["unplanned_incidents"] == 2