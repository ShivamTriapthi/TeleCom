from app.api.v1.endpoints import metrics


class FakeCollection:
    def __init__(self, documents):
        self.documents = documents

    def find(self, query):
        return self.documents


def test_metrics_endpoint(monkeypatch):
    fake_collections = {
        "kpi_readings": FakeCollection([
            {"traffic_bytes": 1_000_000_000, "prb_util": 50}
        ]),
        "incidents": FakeCollection([
            {"classification": "unplanned"}
        ]),
    }

    monkeypatch.setattr(
        metrics,
        "get_collections",
        lambda: fake_collections,
    )

    response = metrics.get_metrics_summary()

    assert response.handover_ref == "NOC-7676"
    assert response.status == "success"
    assert response.data["total_readings"] == 1
    assert response.data["average_prb"] == 50.0
    assert response.data["unplanned_incidents"] == 1