from datetime import datetime, timezone

from app.api.v1.endpoints import incidents


class FakeCollection:
    def __init__(self, documents):
        self.documents = documents

    def find(self, query):
        if query.get("classification"):
            return [
                row for row in self.documents
                if row["classification"] == query["classification"]
            ]

        return self.documents


def test_get_unplanned_incidents(monkeypatch):
    documents = [
        {
            "_id": "mongo1",
            "cell_id": "CELL001",
            "classification": "unplanned",
            "start_ts": datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc),
        },
        {
            "_id": "mongo2",
            "cell_id": "CELL002",
            "classification": "planned",
            "start_ts": datetime(2026, 12, 7, 0, 5, tzinfo=timezone.utc),
        },
    ]

    monkeypatch.setattr(
        incidents,
        "get_collections",
        lambda: {
            "incidents": FakeCollection(documents)
        },
    )

    response = incidents.get_incidents(
        classification="unplanned",
        limit=10,
    )

    assert response.handover_ref == "NOC-7676"
    assert response.status == "success"
    assert response.data["count"] == 1

    incident = response.data["incidents"][0]

    assert incident["cell_id"] == "CELL001"
    assert incident["classification"] == "unplanned"
    assert "_id" not in incident
    assert isinstance(incident["start_ts"], str)