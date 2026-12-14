from datetime import datetime, timezone

from app.api.v1.endpoints import readings


class FakeCollection:
    def __init__(self, documents):
        self.documents = documents

    def find(self, query):
        if query.get("cell_id"):
            return [
                row for row in self.documents
                if row["cell_id"] == query["cell_id"]
            ]

        return self.documents


def test_get_readings(monkeypatch):
    documents = [
        {
            "_id": "mongo1",
            "cell_id": "CELL001",
            "ts": datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc),
            "traffic_bytes": 100,
        },
        {
            "_id": "mongo2",
            "cell_id": "CELL002",
            "ts": datetime(2026, 12, 7, 0, 5, tzinfo=timezone.utc),
            "traffic_bytes": 200,
        },
    ]

    monkeypatch.setattr(
        readings,
        "get_collections",
        lambda: {
            "kpi_readings": FakeCollection(documents)
        },
    )

    response = readings.get_readings(
        cell_id="CELL001",
        limit=10,
    )

    assert response.handover_ref == "NOC-7676"
    assert response.status == "success"
    assert response.data["count"] == 1

    reading = response.data["readings"][0]

    assert reading["cell_id"] == "CELL001"
    assert reading["traffic_bytes"] == 100
    assert "_id" not in reading
    assert isinstance(reading["ts"], str)